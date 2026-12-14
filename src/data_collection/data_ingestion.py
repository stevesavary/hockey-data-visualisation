from typing import TYPE_CHECKING
import pandas as pd
import streamlit as st

from http_client import HttpClient
from config import Tables, TEAMS_API_URL, PLAYERS_API_URL, GAMES_API_URL, SEASON, BASE_GAME_ID

if TYPE_CHECKING:
    from db_manager import DataFrameStore


"""
Class the handles the downloading of raw data from the public API
"""
class DataIngestor:
    def __init__(self, df_store: DataFrameStore) -> None:
        self._df_store = df_store
        self._http_client = HttpClient()


    """
    Returns a boolean value that indicates whether the raw data are already present in the database
    The app will force download the data regardless of the command line if raw data are not available
    """
    @classmethod
    def raw_data_in_db(cls, df_store: DataFrameStore) -> bool:
        return ( 
            df_store.table_has_data(Tables.RAW_TEAM) and
            df_store.table_has_data(Tables.RAW_PLAYER) and
            df_store.table_has_data(Tables.RAW_GAME) and
            df_store.table_has_data(Tables.RAW_SHOT) and
            df_store.table_has_data(Tables.RAW_GK_CHANGE)
        )


    """
    Download the list of teams from the API and stores them in a table
    The payload comes as a list of dictionaries whose most relevant fields are the team's ID, short name and full name
    [
        {
            'teamId': string,
            'shortName': string,
            'name': string
            ...
        },
        ...
    ]
    """
    def _get_teams(self) -> None:
        print('Getting team data from public API')
        payload = self._http_client.fetch_payload(TEAMS_API_URL)
        df = pd.DataFrame(
            payload, 
            columns=['teamId', 'shortName', 'name']
        ).rename(columns={'teamId': 'team_id', 'shortName': 'short_name'})
        print('Saving team data to database')
        self._df_store.save_data(df, Tables.RAW_TEAM)


    """
    Download the list of players from the API and stores them in a table
    The payload comes as a list of dictionaries whose most relevant fields are the player's ID, first name, 
    last name and position. The possible values for position are "goalkeeper", "defender" and "forwarder".
    Only the capitalised first letter is stored in the database
    """
    def _get_players(self) -> None:
        print('Getting player data from public API')
        payload = self._http_client.fetch_payload(PLAYERS_API_URL)
        df = pd.DataFrame(
            payload, 
            columns=['playerId', 'firstName', 'lastName', 'position']
        ).rename(columns={'playerId': 'player_id', 'firstName': 'first_name', 'lastName': 'last_name'})
        df['position'] = df['position'].str[0].str.upper()
        print('Saving player data to database')
        self._df_store.save_data(df, Tables.RAW_PLAYER)


    """
    Download game data from the API
    The https://www.nationalleague.ch/api/games endpoint provides all games played during the curent season,
    whether they are part of the preseason, regular season or playoffs. To limit the app to the regular season
    and to make it possible to visualise data from a season other than the current one, the data are downloaded
    game by game.
    The payload is a JSON structure whose relevant fields are:
    overview: summary of the game, including its ID, both teams, the final score and whether the game went to overtime
    actions: summary of goals, penalties and goalkeeper changes. Used to deduce which shots were taken against an empty
    shotsHome: all shots taken by the home team
    shotsAway: all shots taken by the visiting team
    teamStatsHome: team statistics of the home team, used to retrieve the team's power play time
    teamStatsAway: team statistics of the visiting team, used to retrieve the team's power play time
    lineupHome: the list of players that played for the home team, used to retrive a player's total games played
    lineupAway: the list of players that played for the visiting team, used to retrive a player's total games played
    The data are stored in three tables containing the games, the shots and the goalkeeper changes
    """
    def _get_games(self) -> None:
        print('Getting game data from public API')
        all_game_data = []
        game_id_range = str(SEASON) + BASE_GAME_ID
        for game_id in range(1, 365):
            try:
                payload = self._http_client.fetch_payload(f'{GAMES_API_URL}{game_id_range}{game_id:03d}')
                all_game_data.append(payload)
            except Exception as exp:
                print(f'Exception while fetching data for game {game_id}: {exp}')

        games = [
            {
                'game_id': game_data['overview']['gameId'], 
                'home_team_id': game_data['overview']['homeTeamId'],
                'away_team_id': game_data['overview']['awayTeamId'],
                'home_score': game_data['overview']['homeTeamResult'], 
                'away_score': game_data['overview']['awayTeamResult'],
                'is_overtime': game_data['overview']['isOvertime'],
                'home_pp_time': game_data['teamStatsHome']['ppt'],
                'away_pp_time': game_data['teamStatsAway']['ppt'],
            }
            for game_data in all_game_data
            if 'shotsHome' in game_data and 'shotsAway' in game_data and len(game_data['shotsHome']) > 1 and len(game_data['shotsAway']) > 1
        ]
        df_game = pd.DataFrame(games)

        home_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['homeTeamId'], **shot} 
            for game_data in all_game_data 
            for shot in game_data['shotsHome']
            if 'shotsHome' in game_data
        ]
        away_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['awayTeamId'], **shot} 
            for game_data in all_game_data 
            for shot in game_data['shotsAway']
            if 'shotsAway' in game_data
        ]

        # The EQ / PP / SH in the sit field is given from the point of view of the home team
        # => Modify the list of away shots to give the situation from a point of view of the team taking the shot
        df_shots_home = pd.DataFrame(home_shots)
        df_shots_away = pd.DataFrame(away_shots)
        df_shots_away['sit'] = df_shots_away['sit'].replace({'PP': 'PK', 'PK': 'PP'})
        df_shots = pd.concat([df_shots_home, df_shots_away])
        df_shot = df_shots[['game_id', 'team_id', 'pid', 'sec', 'time', 'type', 'sit', 'posX', 'posY']].rename(columns={'pid': 'player_id'})

        # Extract 'in' and 'out' actions from the actions data to get empty net time to create the is_en variable
        # Format of the actions field:
        # 'actions': [
        #   {
        #       'third': '1',
        #       'actions': [
        #           'teamId': unique ID of the team that did the action
        #           'action': 'goal' / 'faul' / 'in' / 'out',
        #           'time': game time as a string (ex: '4724' = 47 minutes 24 seconds)
        #       ]
        #   },
        #   ... (same for 2nd and 3rd period) ...
        # ]
        gk_actions = [
            {'game_id': game_data['overview']['gameId'], **action}
            for game_data in all_game_data
            for actions_by_period in game_data['actions']
            for action in actions_by_period['actions']
            if 'actions' in game_data and action['action'] in ['in', 'out']
        ]
        df_gk_changes = pd.DataFrame(gk_actions)

        # Extract the list of players that played in the game from the lineup fields
        home_players = [
            {'game_id': game_data['overview']['gameId'], 'player_id': player['playerId']}
            for game_data in all_game_data 
            for line in game_data['lineupHome'] 
            for player in line['players']
        ]
        away_players = [
            {'game_id': game_data['overview']['gameId'], 'player_id': player['playerId']}
            for game_data in all_game_data 
            for line in game_data['lineupAway'] 
            for player in line['players']
        ]
        df_lineup = pd.DataFrame(home_players + away_players)

        print('Saving game data to database')
        self._df_store.save_data(df_game, Tables.RAW_GAME)
        self._df_store.save_data(df_shot, Tables.RAW_SHOT)
        self._df_store.save_data(df_gk_changes, Tables.RAW_GK_CHANGE)
        self._df_store.save_data(df_lineup, Tables.RAW_LINEUP)


    @st.cache_data
    def get_data_from_api(_self) -> None:
        _self._get_teams()
        _self._get_players()
        _self._get_games()
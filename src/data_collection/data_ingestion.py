from typing import TYPE_CHECKING
import pandas as pd
import streamlit as st

from http_client import HttpClient
from config import Tables, TEAMS_API_URL, PLAYERS_API_URL, GAMES_API_URL, SEASON, BASE_GAME_ID, GAMES_PER_SEASON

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
    Returns the list of game IDs to download. 
    It is either the list of all game IDs, or just those that are not yet stored in the database,
    depending on the download_all parameters
    """
    def get_games_to_download(self, download_all: bool) -> list[str]:
        game_id_range = str(SEASON) + BASE_GAME_ID
        all_game_id = [f'{game_id_range}{game_num:03d}' for game_num in range(1, GAMES_PER_SEASON + 1)]

        if download_all:
            return all_game_id

        df_games_in_db = self._df_store.load_data(f'SELECT game_id FROM {Tables.RAW_GAME}')
        games_in_db = set(df_games_in_db['game_id'])

        return [game_id for game_id in all_game_id if game_id not in games_in_db]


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
    def _get_games(self, download_all: bool) -> None:
        print('Getting game data from public API')
        all_game_data = []
        games_to_download = self.get_games_to_download(download_all)
        for game_id in games_to_download:
            try:
                print(f'Downloading data for game {game_id}')
                payload = self._http_client.fetch_payload(f'{GAMES_API_URL}{game_id}')
                if payload is not None and payload.get('overview', {}).get('status') == 'finished':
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
        ]
        df_game = pd.DataFrame(games)

        home_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['homeTeamId'], **shot} 
            for game_data in all_game_data 
            for shot in game_data['shotsHome']
            if 'shotsHome' in game_data and len(game_data['shotsHome']) > 1
        ]
        away_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['awayTeamId'], **shot} 
            for game_data in all_game_data 
            for shot in game_data['shotsAway']
            if 'shotsAway' in game_data and len(game_data['shotsAway']) > 1
        ]

        if len(home_shots) > 0 and len(away_shots) > 0:
            # The EQ / PP / SH in the sit field is given from the point of view of the home team
            # => Modify the list of away shots to give the situation from a point of view of the team taking the shot
            df_shots_home = pd.DataFrame(home_shots)
            df_shots_away = pd.DataFrame(away_shots)
            df_shots_away['sit'] = df_shots_away['sit'].replace({'PP': 'PK', 'PK': 'PP'})
            df_shots = pd.concat([df_shots_home, df_shots_away])
            df_shots = df_shots[['game_id', 'team_id', 'pid', 'sec', 'time', 'type', 'sit', 'posX', 'posY']].rename(columns={'pid': 'player_id'})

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
            self._df_store.save_data(df_game, Tables.RAW_GAME, replace=download_all)
            self._df_store.save_data(df_shots, Tables.RAW_SHOT, replace=download_all)
            self._df_store.save_data(df_gk_changes, Tables.RAW_GK_CHANGE, replace=download_all)
            self._df_store.save_data(df_lineup, Tables.RAW_LINEUP, replace=download_all)


    @st.cache_data
    def get_data_from_api(_self, download_all: bool) -> None:
        _self._get_teams()
        _self._get_players()
        _self._get_games(download_all)
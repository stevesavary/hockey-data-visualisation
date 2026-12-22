from __future__ import annotations
from typing import TYPE_CHECKING
import pandas as pd

from config import Tables, BASE_GAME_ID, GAMES_PER_SEASON
from .api_client import ApiClient
from .data_transformer import DataTransformer

if TYPE_CHECKING:
    from db_manager import DataFrameStore


"""
Class the handles the downloading of raw data from the public API
"""
class DataIngestor:
    def __init__(self, df_store: DataFrameStore, season: int) -> None:
        self._df_store = df_store
        self._season = season
        self._api_client = ApiClient(season)
        self._data_transformer = DataTransformer()


    """
    Returns a boolean value that indicates whether the raw data are already present in the database
    The app will force download the data regardless of the command line if raw data are not available
    """
    @staticmethod
    def raw_data_in_db(df_store: DataFrameStore) -> bool:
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
        game_id_range = str(self._season) + BASE_GAME_ID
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
        print('Getting team data from API')
        teams = self._api_client.get_teams()
        df = pd.DataFrame(
            teams, 
            columns=['teamId', 'shortName', 'name']
        ).rename(columns={'teamId': 'team_id', 'shortName': 'short_name'})
        print('Saving team data to database')
        self._df_store.save_data(df, Tables.RAW_TEAM)


    """
    Download the list of players from the API and stores them in a table
    The payload comes as a list of dictionaries whose most relevant fields are the player's ID, first name, 
    last name and position. 
    The possible values for position are "goalkeeper", "defender" and "forwarder",
    only the capitalised first letter is stored in the database
    """
    def _get_players(self) -> None:
        print('Getting player data from API')
        players = self._api_client.get_players()
        df = pd.DataFrame(
            players, 
            columns=['playerId', 'firstName', 'lastName', 'position']
        ).rename(columns={'playerId': 'player_id', 'firstName': 'first_name', 'lastName': 'last_name'})
        df['position'] = df['position'].str[0].str.upper()
        print('Saving player data to database')
        self._df_store.save_data(df, Tables.RAW_PLAYER)


    """
    Download game data from the API
    The payload is a JSON structure whose relevant fields are:
    overview: summary of the game, including its ID, both teams, the final score and whether the game went to overtime
    actions: summary of goals, penalties and goalkeeper changes. Used to deduce which shots were taken against an empty
    shotsHome: all shots taken by the home team
    shotsAway: all shots taken by the visiting team
    teamStatsHome: team statistics of the home team, used to retrieve the team's power play time
    teamStatsAway: team statistics of the visiting team, used to retrieve the team's power play time
    lineupHome: the list of players that played for the home team, used to retrive a player's total games played
    lineupAway: the list of players that played for the visiting team, used to retrive a player's total games played
    The data are stored in tables containing the games, the shots, the lineups and the goalkeeper changes
    """
    def _get_games(self, download_all: bool) -> None:
        print('Getting game data from API')
        games_to_download = self.get_games_to_download(download_all)
        all_game_data = self._api_client.get_games(games_to_download)
        
        df_game = self._data_transformer.transform_games(all_game_data)
        df_shots = self._data_transformer.transform_shots(all_game_data)
        df_gk_changes = self._data_transformer.transform_goalkeeper_changes(all_game_data)
        df_lineup = self._data_transformer.transform_lineups(all_game_data)

        print('Saving game data to database')
        self._df_store.save_data(df_game, Tables.RAW_GAME, replace=download_all)
        self._df_store.save_data(df_shots, Tables.RAW_SHOT, replace=download_all)
        self._df_store.save_data(df_gk_changes, Tables.RAW_GK_CHANGE, replace=download_all)
        self._df_store.save_data(df_lineup, Tables.RAW_LINEUP, replace=download_all)


    def get_data_from_api(self, download_all: bool) -> None:
        self._get_teams()
        self._get_players()
        self._get_games(download_all)
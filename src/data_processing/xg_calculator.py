from typing import Any

import pandas as pd
import numpy as np
import math
import joblib

from db_manager import DataFrameStore
from config import Tables, SEASON


POSX_GOAL = 15
POSY_GOAL = 4
FEATURE_COLUMNS = [
    '_row_id',
    'distance',
    'angle',
    'is_pp',
    'is_sh',
    'time_since_last_shot_capped',
    'is_same_team',
    'is_rebound',
    'is_rush',
    'is_en'
]


"""
Class that handles xG calculations
"""
class XgCalculator:
    def __init__(self, df_store: DataFrameStore) -> None:
        self._df_store = df_store
        self._df_shot_data = pd.DataFrame()
        self._df_gk_changes = pd.DataFrame()


    """
    Load the raw shot and goalkeeper change data
    """
    def _load_data(self) -> None:
        self._df_shot_data = self._df_store.load_data(f'SELECT * FROM {Tables.RAW_SHOT}')
        self._df_gk_changes = self._df_store.load_data(f'SELECT * FROM {Tables.RAW_GK_CHANGE}')

        # Remove blocked shots and duplicates
        self._df_shot_data = self._df_shot_data[self._df_shot_data['type'] != 'BLOCK'].copy().reset_index(drop=True)
        self._df_shot_data = self._df_shot_data.drop_duplicates(subset=['game_id', 'team_id', 'player_id', 'sec', 'time', 'posX', 'posY', 'type'])

        # Add position relative to goal
        self._df_shot_data['posXToGoal'] = self._df_shot_data['posX'] - POSX_GOAL
        self._df_shot_data['posYToGoal'] = self._df_shot_data['posY'] - POSY_GOAL


    """
    Get all inputs required by the model from the raw data:
    distance: the distance to the net from which the shot is taken
    angle: The angle to the centre of the net from where the shot was taken.
    is_pp: Whether a shot was taken on the power play.
    is_sh: Whether a shot was taken while shorthanded.
    is_en: Whether a shot was taken against an empty net.
    time_since_last_shot_capped: How many seconds after the previous shot a given shot happens. Capped at 20s.
    is_same_team: Whether the previous shot was taken by the same team.
    is_rebound: Whether a shot comes off a rebound.
    is_rush: Whether a shot comes from a counterattack.    
    """
    def _preprocess_data(self) -> pd.DataFrame:
        df_shot_data_for_model = self._df_shot_data.copy()

        # Calculate shot position
        df_shot_data_for_model['distance'] = np.sqrt(df_shot_data_for_model['posXToGoal']**2 + df_shot_data_for_model['posYToGoal']**2)
        df_shot_data_for_model['angle'] = np.arctan(np.abs(df_shot_data_for_model['posXToGoal'] / df_shot_data_for_model['posYToGoal']))

        # Shots from behind the net should have an angle between pi/2 and pi
        df_shot_data_for_model.loc[df_shot_data_for_model['posYToGoal'] < 0, 'angle'] = math.pi - df_shot_data_for_model['angle']

        # Variable for PP / SH situations
        df_shot_data_for_model['is_pp'] = np.where(df_shot_data_for_model['sit'] == 'PP', 1, 0)
        df_shot_data_for_model['is_sh'] = np.where(df_shot_data_for_model['sit'] == 'PK', 1 ,0)

        # Calculate time since last shot
        df_shot_data_for_model = df_shot_data_for_model.sort_values(by=['game_id', 'time'])
        df_shot_data_for_model['prev_game_id'] = df_shot_data_for_model['game_id'].shift(1)
        df_shot_data_for_model['prev_team_id'] = df_shot_data_for_model['team_id'].shift(1)
        df_shot_data_for_model['prev_time'] = df_shot_data_for_model['time'].shift(1)
        df_shot_data_for_model['raw_time_elapsed'] = df_shot_data_for_model['time'] - df_shot_data_for_model['prev_time']

        # Set time since last shot to 999 for the first shot of a game
        df_shot_data_for_model['time_since_last_shot'] = np.where(
            df_shot_data_for_model['game_id'] == df_shot_data_for_model['prev_game_id'], 
            df_shot_data_for_model['raw_time_elapsed'], 
            999
        )

        # Cap time since last shot to 20s
        df_shot_data_for_model['time_since_last_shot_capped'] = df_shot_data_for_model['time_since_last_shot'].clip(upper=20)

        df_shot_data_for_model['is_same_team'] = np.where(
            (df_shot_data_for_model['game_id'] == df_shot_data_for_model['prev_game_id']) & (df_shot_data_for_model['team_id'] == df_shot_data_for_model['prev_team_id']), 
            1, 
            0
        )

        # Flag for rebounds
        df_shot_data_for_model['is_rebound'] = np.where((
            df_shot_data_for_model['time_since_last_shot'] <= 3) & (df_shot_data_for_model['is_same_team'] == 1), 
            1, 
            0
        )

        # Flag for rushes
        df_shot_data_for_model['is_rush'] = np.where(
            (df_shot_data_for_model['time_since_last_shot'] <= 8) & (df_shot_data_for_model['is_same_team'] == 0), 
            1, 
            0
        )

        # Flag for shots taken against an empty net
        en_times = self._get_en_times()
        df_shot_data_for_model['is_en'] = df_shot_data_for_model.apply(lambda row: self._get_is_en(row, en_times), axis=1)

        # Keep only model features
        df_shot_data_for_model = df_shot_data_for_model[FEATURE_COLUMNS]

        return df_shot_data_for_model


    """
    Turns the string encode game time from the "actions" field into a timestamp in seconds as used in the 
    "shotsHome" and "shotsAway" fields
    Ex: "4724" = 47 minutes 24 seconds = 2844 seconds
    """
    def _get_time_sec(self, time_str: str) -> int:
        time_str = time_str.zfill(3)
        min, sec = int(time_str[:-2]), int(time_str[-2:])
        return min*60 + sec


    """
    Receives a dataframe with goalkeeper actions with columns

    "game_id": unique ID of the game in which the goalkeeper was pulled or put back in
    "teamId": unique ID of the team that pulled or put back the goalkeeper
    "action": "in" / "out"
    "time": game time as a string (ex: "4724" = 47 minutes 24 seconds)

    Returns a list of dictonaries containing all the period in which a team pulled its goalkeeper with format
    {
        "game_id": unique ID of the game in which the goalkeeper was pulled
        "team_id": unique ID of the team that pulled the goalkeeper
        "gk_out": the game time (in seconds) at which the goalkeeper was pulled
        "gk_in": the game time (in seconds) at which the goalkeeper was put back 
                (3600 if a team ends regulation with the goalkeeper pulled, 3900 if a team ends overtime with the goalkeeper pulled)
    }
    """
    def _get_en_times(self) -> list[dict]:
        self._df_gk_changes = self._df_gk_changes.sort_values(by=['game_id', 'teamId', 'time'])
        gk_actions = self._df_gk_changes.to_dict(orient='records')

        en_times = []
        for gk_action in gk_actions:  
            if gk_action['action'] == 'out':
                time_sec = self._get_time_sec(gk_action['time'])
                en_time = {
                    'game_id': gk_action['game_id'],
                    'team_id': str(gk_action['teamId']),
                    'gk_out': time_sec,
                    'gk_in': 3900 if time_sec > 3600 else 3600
                }
                en_times.append(en_time)
            if gk_action['action'] == 'in':
                en_times[-1]['gk_in'] = self._get_time_sec(gk_action['time'])

        return en_times


    """
    Receives a row from the shot dataframe and the list of time periods in which a goalkeeper was pulled built by
    the get_en_times function
    Returns a boolean that says whether a shot was taken against an empty net
    """
    def _get_is_en(self, row: pd.Series, en_times: list[dict]) -> bool:
        return any(
            en_time['gk_out'] <= row['time'] <= en_time['gk_in'] 
            for en_time in en_times 
            if row['team_id'] != en_time['team_id'] and row['game_id'] == en_time['game_id']
        )


    """
    Load the xG model
    """
    def _get_model(self) -> Any:
        model_file_name = f'xg_model_{SEASON}'
        return joblib.load(f'model/{model_file_name}.joblib')


    """
    Add xG value to every shot stored in the shot table.
    """
    def calculate_xg(self) -> None:
        self._load_data()

        self._df_shot_data['_row_id'] = np.arange(len(self._df_shot_data))
        df_shot_data_for_model = self._preprocess_data()
        row_ids = df_shot_data_for_model['_row_id'].to_numpy()

        xg_model = self._get_model()
        xg_calc = xg_model.predict_proba(df_shot_data_for_model.drop(columns='_row_id'))[:, 1]

        predictions = pd.Series(xg_calc, index=row_ids)

        self._df_shot_data['xg'] = self._df_shot_data['_row_id'].map(predictions)

        self._df_shot_data.drop(columns='_row_id', inplace=True)
        self._df_store.save_data(self._df_shot_data, Tables.PROCESSED_SHOT)
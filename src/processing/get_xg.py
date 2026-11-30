import pandas as pd
import numpy as np
import joblib

from db_manager import DataFrameStore
from config import SHOT_TABLE


POSX_GOAL = 0.5
POSY_GOAL = 4/24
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


def preprocess_data(df_shot_data: pd.DataFrame) -> pd.DataFrame:
    # Calculer distance au but
    df_shot_data['distance'] = np.sqrt((df_shot_data['posXPercentage'] - POSX_GOAL)**2 + (df_shot_data['posYPercentage'] - POSY_GOAL)**2)

    # Calculer angle par rapport au but
    df_shot_data['angle'] = np.arctan(np.abs((df_shot_data['posXPercentage'] - POSX_GOAL)/(df_shot_data['posYPercentage'] - POSY_GOAL)))

    # Créer variables pour situations PP / SH
    df_shot_data['is_pp'] = np.where(df_shot_data['sit'] == 'PP', 1, 0)
    df_shot_data['is_sh'] = np.where(df_shot_data['sit'] == 'PK', 1 ,0)

    # Calculer temps depuis dernier tir
    df_shot_data = df_shot_data.sort_values(by=['game_id', 'time'])
    df_shot_data['prev_game_id'] = df_shot_data['game_id'].shift(1)
    df_shot_data['prev_team_id'] = df_shot_data['team_id'].shift(1)
    df_shot_data['prev_time'] = df_shot_data['time'].shift(1)
    df_shot_data['raw_time_elapsed'] = df_shot_data['time'] - df_shot_data['prev_time']

    # temps depuis le dernier tir = 999 pour 1er tir d'un match
    df_shot_data['time_since_last_shot'] = np.where(
        df_shot_data['game_id'] == df_shot_data['prev_game_id'], 
        df_shot_data['raw_time_elapsed'], 
        999
    )

    # limiter à 20s la durée entre deux tirs
    df_shot_data['time_since_last_shot_capped'] = df_shot_data['time_since_last_shot'].clip(upper=20)

    df_shot_data['is_same_team'] = np.where(
        (df_shot_data['game_id'] == df_shot_data['prev_game_id']) & (df_shot_data['team_id'] == df_shot_data['prev_team_id']), 
        1, 
        0
    )

    # Flag pour les rebonds
    df_shot_data['is_rebound'] = np.where((
        df_shot_data['time_since_last_shot'] <= 3) & (df_shot_data['is_same_team'] == 1), 
        1, 
        0
    )

    # Flag pour les contres
    df_shot_data['is_rush'] = np.where(
        (df_shot_data['time_since_last_shot'] <= 8) & (df_shot_data['is_same_team'] == 0), 
        1, 
        0
    )

    # Nettoyer le dataframe
    df_shot_data = df_shot_data[FEATURE_COLUMNS]

    return df_shot_data



def get_xg(dfs: DataFrameStore):
    df_shot_data = dfs.load_data(f'SELECT * FROM {SHOT_TABLE}')
    df_shot_data = df_shot_data[df_shot_data['type'] != 'BLOCK'].copy().reset_index(drop=True)

    df_shot_data['_row_id'] = np.arange(len(df_shot_data))
    df_shot_data_for_model = preprocess_data(df_shot_data)
    row_ids = df_shot_data_for_model['_row_id'].to_numpy()

    xg_model = joblib.load('model/xg_model.joblib')
    xg_calc = xg_model.predict_proba(df_shot_data_for_model.drop(columns='_row_id'))[:, 1]

    predictions = pd.Series(xg_calc, index=row_ids)

    df_shot_data['xg_calc'] = df_shot_data['_row_id'].map(predictions)

    df_shot_data.drop(columns='_row_id', inplace=True)
    dfs.save_data(df_shot_data, SHOT_TABLE)
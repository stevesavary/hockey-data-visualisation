import pandas as pd
import numpy as np
import math
import joblib

from db_manager import DataFrameStore
from config import SHOT_TABLE, GK_CHANGE_TABLE, SEASON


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


def preprocess_data(df_shot_data: pd.DataFrame, df_gk_changes: pd.DataFrame) -> pd.DataFrame:
    # Remove duplicates
    df_shot_data = df_shot_data.drop_duplicates(subset=['game_id', 'team_id', 'player_id', 'sec', 'time', 'posX', 'posY', 'type'])

    # Calculate shot position
    df_shot_data['distance'] = np.sqrt((df_shot_data['posX'] - POSX_GOAL)**2 + (df_shot_data['posY'] - POSY_GOAL)**2)
    df_shot_data['angle'] = np.arctan(np.abs((df_shot_data['posX'] - POSX_GOAL)/(df_shot_data['posY'] - POSY_GOAL)))
    df_shot_data['posXToGoal'] = df_shot_data['posX'] - POSX_GOAL
    df_shot_data['posYToGoal'] = df_shot_data['posY'] - POSY_GOAL

    # Shots from behind the net should have an angle between pi/2 and pi
    df_shot_data.loc[df_shot_data['posYToGoal'] < 0, 'angle'] = math.pi - df_shot_data['angle']

    # Variable for PP / SH situations
    df_shot_data['is_pp'] = np.where(df_shot_data['sit'] == 'PP', 1, 0)
    df_shot_data['is_sh'] = np.where(df_shot_data['sit'] == 'PK', 1 ,0)

    # Calculate time since last shot
    df_shot_data = df_shot_data.sort_values(by=['game_id', 'time'])
    df_shot_data['prev_game_id'] = df_shot_data['game_id'].shift(1)
    df_shot_data['prev_team_id'] = df_shot_data['team_id'].shift(1)
    df_shot_data['prev_time'] = df_shot_data['time'].shift(1)
    df_shot_data['raw_time_elapsed'] = df_shot_data['time'] - df_shot_data['prev_time']

    # Set time since last shot to 999 for the first shot of a game
    df_shot_data['time_since_last_shot'] = np.where(
        df_shot_data['game_id'] == df_shot_data['prev_game_id'], 
        df_shot_data['raw_time_elapsed'], 
        999
    )

    # Cap time since last shot to 20s
    df_shot_data['time_since_last_shot_capped'] = df_shot_data['time_since_last_shot'].clip(upper=20)

    df_shot_data['is_same_team'] = np.where(
        (df_shot_data['game_id'] == df_shot_data['prev_game_id']) & (df_shot_data['team_id'] == df_shot_data['prev_team_id']), 
        1, 
        0
    )

    # Flag for rebounds
    df_shot_data['is_rebound'] = np.where((
        df_shot_data['time_since_last_shot'] <= 3) & (df_shot_data['is_same_team'] == 1), 
        1, 
        0
    )

    # Flag for rushes
    df_shot_data['is_rush'] = np.where(
        (df_shot_data['time_since_last_shot'] <= 8) & (df_shot_data['is_same_team'] == 0), 
        1, 
        0
    )

    # Flag for shots taken against an empty net
    en_times = get_en_times(df_gk_changes)
    df_shot_data['is_en'] = df_shot_data.apply(lambda row: get_is_en(row, en_times), axis=1)

    # Keep only model features
    df_shot_data = df_shot_data[FEATURE_COLUMNS]

    return df_shot_data


"""
Turns the string encode game time from the "actions" field into a timestamp in seconds as used in the 
"shotsHome" and "shotsAway" fields
Ex: "4724" = 47 minutes 24 seconds = 2844 seconds
"""
def get_time_sec(time_str: str) -> int:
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
def get_en_times(df_gk_actions: pd.DataFrame) -> list[dict]:
    df_gk_actions = df_gk_actions.sort_values(by=['game_id', 'teamId', 'time'])
    gk_actions = df_gk_actions.to_dict(orient='records')

    en_times = []
    for gk_action in gk_actions:    
        if gk_action['action'] == 'out':
            time_sec = get_time_sec(gk_action['time'])
            en_time = {
                'game_id': gk_action['game_id'],
                'team_id': str(gk_action['teamId']),
                'gk_out': time_sec,
                'gk_in': 3900 if time_sec > 3600 else 3600
            }
            en_times.append(en_time)
        if gk_action['action'] == 'in':
            en_times[-1]['gk_in'] = get_time_sec(gk_action['time'])

    return en_times


"""
Receives a row from the shot dataframe and the list of time periods in which a goalkeeper was pulled built by
the get_en_times function
Returns a boolean that says whether a shot was taken against an empty net
"""
def get_is_en(row: pd.Series, en_times: list[dict]) -> bool:
    return any(
        en_time['gk_out'] <= row['time'] <= en_time['gk_in'] 
        for en_time in en_times 
        if row['team_id'] != en_time['team_id'] and row['game_id'] == en_time['game_id']
    )


def get_xg(df_store: DataFrameStore):
    df_shot_data = df_store.load_data(f'SELECT * FROM {SHOT_TABLE}')
    df_shot_data = df_shot_data[df_shot_data['type'] != 'BLOCK'].copy().reset_index(drop=True)

    df_gk_changes = df_store.load_data(f'SELECT * FROM {GK_CHANGE_TABLE}')

    df_shot_data['_row_id'] = np.arange(len(df_shot_data))
    df_shot_data_for_model = preprocess_data(df_shot_data, df_gk_changes)
    row_ids = df_shot_data_for_model['_row_id'].to_numpy()

    model_file_name = f'xg_model_{SEASON}'
    xg_model = joblib.load(f'model/{model_file_name}.joblib')
    xg_calc = xg_model.predict_proba(df_shot_data_for_model.drop(columns='_row_id'))[:, 1]

    predictions = pd.Series(xg_calc, index=row_ids)

    df_shot_data['xg'] = df_shot_data['_row_id'].map(predictions)

    df_shot_data.drop(columns='_row_id', inplace=True)
    df_store.save_data(df_shot_data, SHOT_TABLE)
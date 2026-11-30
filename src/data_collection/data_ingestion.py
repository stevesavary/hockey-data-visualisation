from typing import TYPE_CHECKING

from http_request import fetch_payload
import pandas as pd

from config import (
    TEAMS_API_URL, TEAM_TABLE, PLAYERS_API_URL, PLAYER_TABLE, GAMES_API_URL, 
    SEASON, GAME_TABLE, SHOT_TABLE, GK_CHANGE_TABLE, BASE_GAME_ID
)

if TYPE_CHECKING:
    from db_manager import DataFrameStore


def get_teams(df_store: DataFrameStore) -> None:
    print('Getting team data from public API')
    payload = fetch_payload(TEAMS_API_URL)
    df = pd.DataFrame(
        payload, 
        columns=['teamId', 'shortName', 'name']
    ).rename(columns={'teamId': 'team_id', 'shortName': 'short_name'})
    print('Saving team data to database')
    df_store.save_data(df, TEAM_TABLE)


def get_players(df_store: DataFrameStore) -> None:
    print('Getting player data from public API')
    payload = fetch_payload(PLAYERS_API_URL)
    df = pd.DataFrame(
        payload, 
        columns=['playerId', 'firstName', 'lastName', 'position']
    ).rename(columns={'playerId': 'player_id', 'firstName': 'first_name', 'lastName': 'last_name'})
    print('Saving player data to database')
    df_store.save_data(df, PLAYER_TABLE)


def get_games(df_store: DataFrameStore) -> None:
    print('Getting game data from public API')
    all_game_data = []
    game_id_range = str(SEASON) + BASE_GAME_ID
    for game_id in range(1, 365):
        try:
            payload = fetch_payload(f'{GAMES_API_URL}{game_id_range}{game_id:03d}')
        except Exception as exp:
            print(f'Exception while fetching data for game {game_id}: {exp}')
        all_game_data.append(payload)

    games = [
        {
            'game_id': game_data['overview']['gameId'], 
            'home_team_id': game_data['overview']['homeTeamId'],
            'away_team_id': game_data['overview']['awayTeamId'],
            'home_score': game_data['overview']['homeTeamResult'], 
            'away_score': game_data['overview']['awayTeamResult'],
            'is_overtime': game_data['overview']['isOvertime'],
            'home_xg': game_data['shotsHome'][-1]['xgSum'],
            'away_xg': game_data['shotsAway'][-1]['xgSum']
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
    df_shot = pd.DataFrame(
        home_shots + away_shots, 
        columns=['game_id', 'team_id', 'pid', 'time', 'type', 'sit', 'posXPercentage', 'posYPercentage', 'xg']
    ).rename(columns={'pid': 'player_id'})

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

    print('Saving game data to database')
    df_store.save_data(df_game, GAME_TABLE)
    df_store.save_data(df_shot, SHOT_TABLE)
    df_store.save_data(df_gk_changes, GK_CHANGE_TABLE)


def ingest_data(df_store: DataFrameStore) -> None:
    get_teams(df_store)
    get_players(df_store)
    get_games(df_store)


def data_in_db(df_store: DataFrameStore) -> bool:
    return ( 
       df_store.table_has_data(TEAM_TABLE) and
       df_store.table_has_data(PLAYER_TABLE) and
       df_store.table_has_data(GAME_TABLE) and
       df_store.table_has_data(SHOT_TABLE) and
       df_store.table_has_data(GK_CHANGE_TABLE)
    )
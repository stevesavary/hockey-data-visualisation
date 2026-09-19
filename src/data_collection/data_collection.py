from typing import TYPE_CHECKING

from http_request import fetch_payload
import pandas as pd

if TYPE_CHECKING:
    from db_manager import DataFrameStore


TEAMS_API = "https://www.nationalleague.ch/api/teams"
PLAYERS_API = "https://www.nationalleague.ch/api/player"
GAMES_API = "https://www.nationalleague.ch/api/games/"

TEAM_TABLE = "team"
PLAYER_TABLE = "player"
GAME_TABLE = "game"
SHOT_TABLE = "shot"


def get_teams(df_store: DataFrameStore) -> None:
    payload = fetch_payload(TEAMS_API)
    df = pd.DataFrame(
        payload, 
        columns=["teamId", "shortName", "name"]
    ).rename(columns={"teamId": "team_id", "shortName": "short_name"})
    df_store.save_data(df, TEAM_TABLE)


def get_players(df_store: DataFrameStore) -> None:
    payload = fetch_payload(PLAYERS_API)
    df = pd.DataFrame(
        payload, 
        columns=["playerId", "firstName", "lastName"]
    ).rename(columns={"playerId": "player_id", "firstName": "first_name", "lastName": "last_name"})
    df_store.save_data(df, PLAYER_TABLE)


def get_games(df_store: DataFrameStore) -> None:
    data = []
    for game_id in range(20261105000001, 20261105000365):
        payload = fetch_payload(GAMES_API + str(game_id))
        data.append(payload)

    games = [
        {
            "game_id": game_data["overview"]["gameId"] , 
            "home_team_id": game_data["overview"]["homeTeamId"],
            "away_team_id": game_data["overview"]["awayTeamId"],
            "home_score": game_data["overview"]["homeTeamResult"], 
            "away_score": game_data["overview"]["awayTeamResult"],
            "is_overtime": game_data["overview"]["isOvertime"],
            "home_xg": game_data["shotsHome"][-1]["xgSum"],
            "away_xg": game_data["shotsAway"][-1]["xgSum"]
        }
        for game_data in data
        if "shotsHome" in game_data and "shotsAway" in game_data 
    ]
    df_game = pd.DataFrame(games)
    df_store.save_data(df_game, GAME_TABLE)

    home_shots = [
        {"game_id": game_data["overview"]["gameId"], "team_id": game_data["overview"]["homeTeamId"], **shot} 
        for game_data in data 
        for shot in game_data["shotsHome"]
        if "shotsHome" in game_data
    ]
    away_shots = [
        {"game_id": game_data["overview"]["gameId"], "team_id": game_data["overview"]["awayTeamId"], **shot} 
        for game_data in data 
        for shot in game_data["shotsAway"]
        if "shotsAway" in game_data
    ]
    df_shot = pd.DataFrame(
        home_shots + away_shots, 
        columns=["game_id", "team_id", "pid", "time", "type", "xg"]
    ).rename(columns={"pid": "player_id"})
    df_store.save_data(df_shot, SHOT_TABLE)


def get_data(df_store: DataFrameStore) -> None:
    get_teams(df_store)
    get_players(df_store)
    get_games(df_store)
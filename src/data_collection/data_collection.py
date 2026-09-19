from typing import TYPE_CHECKING

from http_request import fetch_payload
import pandas as pd

if TYPE_CHECKING:
    from db_manager import DataFrameStore


TEAMS_API = "https://www.nationalleague.ch/api/teams"
PLAYERS_API = "https://www.nationalleague.ch/api/player"
GAMES_API = "https://www.nationalleague.ch/api/games"

TEAM_TABLE = "team"
PLAYER_TABLE = "player"


def get_teams(df_store: DataFrameStore) -> None:
    payload = fetch_payload(TEAMS_API)
    df = pd.DataFrame(payload, columns=["teamId", "shortName", "name"])
    df_store.save_data(df, TEAM_TABLE)


def get_players(df_store: DataFrameStore) -> None:
    payload = fetch_payload(PLAYERS_API)
    df = pd.DataFrame(payload, columns=["playerId", "firstName", "lastName"])
    df_store.save_data(df, PLAYER_TABLE)


def get_data(df_store: DataFrameStore) -> None:
    get_teams(df_store)
    get_players(df_store)
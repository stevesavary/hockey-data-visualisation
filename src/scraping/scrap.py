from http_request import fetch_payload
import pandas as pd


def scrap_teams(url: str):
    payload = fetch_payload(url)
    df = pd.DataFrame(payload, columns=["teamId", "shortName", "name"])
    return df


def scrap_players(url: str):
    payload = fetch_payload(url)
    df = pd.DataFrame(payload, columns=["playerId", "firstName", "lastName"])
    return df
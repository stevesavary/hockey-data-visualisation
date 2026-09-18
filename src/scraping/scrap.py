from http_request import fetch_payload
import pandas as pd


def scrap_teams(url: str):
    payload = fetch_payload(url)
    if payload:
        df = pd.DataFrame(payload, columns=['teamId', 'shortName', 'name'])
        return df
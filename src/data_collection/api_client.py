from typing import Any

from config import GAMES_API_URL, PLAYERS_API_URL, TEAMS_API_URL
from http_client import HttpClient


class ApiClient:
    def __init__(self, season: int):
        self._season = season
        self._http_client = HttpClient()


    def get_teams(self) -> list[dict[str, Any]]:
        return self._http_client.fetch_payload(f'{TEAMS_API_URL}?season={self._season}')


    def get_players(self) -> list[dict[str, Any]]:
        return self._http_client.fetch_payload(f'{PLAYERS_API_URL}?season={self._season}')


    """
    Download game data from the API
    The https://www.nationalleague.ch/api/games endpoint provides all games played during the curent season,
    whether they are part of the preseason, regular season or playoffs. To limit the app to the regular season
    and to make it possible to visualise data from a season other than the current one, the data are downloaded
    game by game.
    """
    def get_games(self, game_list: list[str]) -> list[dict[str, Any]]:
        all_game_data = []
        
        for game_id in game_list:
            try:
                print(f'Downloading data for game {game_id}')
                payload = self._http_client.fetch_payload(f'{GAMES_API_URL}{game_id}')
                if payload is not None and payload.get('overview', {}).get('status') == 'finished':
                    all_game_data.append(payload)
            except Exception as exp:
                print(f'Exception while fetching data for game {game_id}: {exp}')

        return all_game_data
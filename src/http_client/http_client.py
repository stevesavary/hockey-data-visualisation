from typing import Any
import requests


class APIRequestError(Exception):
    pass


"""
Http Client used to retrieve data from the API
"""
class HttpClient:
    """
    Send a GET request to the provided URL and returns the JSON payload
    """
    def fetch_payload(self, url: str, timeout: float = 5) -> Any:
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as error:
            raise APIRequestError(f'Http request failed for {url}. Error: {error}') from error
        
        except ValueError as error:
            raise APIRequestError(f'Http request for {url} did not return valid json: {response.text}') from error
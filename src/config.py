from typing import Final

SEASON: Final[int] = 2027
DB_PATH: Final[str] = f'db/data_{SEASON}.db'

class Tables:
    TEAM: Final[str] = 'team'
    PLAYER: Final[str] = 'player'
    GAME: Final[str] = 'game'
    SHOT: Final[str] = 'shot'
    GK_CHANGE: Final[str] = 'gk_change'
    TEAM_STAT: Final[str] = 'team_stat'
    PLAYER_STAT: Final[str] = 'player_stat'
    GAME_XG: Final[str] = 'game_xg'
    XG_STANDING: Final[str] = 'xg_standing'

TEAMS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/teams'
PLAYERS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/player'
GAMES_API_URL: Final[str] = 'https://www.nationalleague.ch/api/games/'
BASE_GAME_ID: Final[str] = '1105000'
from typing import Final

SEASON: Final[int] = 2027
DB_PATH: Final[str] = f'db/data_{SEASON}.db'

class Tables:
    TEAM_TABLE: Final[str] = 'team'
    PLAYER_TABLE: Final[str] = 'player'
    GAME_TABLE: Final[str] = 'game'
    SHOT_TABLE: Final[str] = 'shot'
    GK_CHANGE_TABLE: Final[str] = 'gk_change'
    TEAM_STAT_TABLE: Final[str] = 'team_stat'
    PLAYER_STAT_TABLE: Final[str] = 'player_stat'
    GAME_XG_TABLE: Final[str] = 'game_xg'

TEAMS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/teams'
PLAYERS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/player'
GAMES_API_URL: Final[str] = 'https://www.nationalleague.ch/api/games/'
BASE_GAME_ID: Final[str] = '1105000'
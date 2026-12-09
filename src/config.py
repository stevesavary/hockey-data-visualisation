from typing import Final

SEASON: Final[int] = 2027
DB_PATH: Final[str] = f'db/data_{SEASON}.db'

# Database tables names
class Tables:
    TEAM: Final[str] = 'team'
    PLAYER: Final[str] = 'player'
    GAME: Final[str] = 'game'
    SHOT: Final[str] = 'shot'
    GK_CHANGE: Final[str] = 'gk_change'
    TEAM_STATS: Final[str] = 'team_stat'
    PLAYER_STATS: Final[str] = 'player_stat'
    GAME_XG: Final[str] = 'game_xg'
    XG_STANDINGS: Final[str] = 'xg_standing'
    SHOTS_BREAKDOWN: Final[str] = 'shots_breakdown'
    POWERPLAY_XG: Final[str] = 'powerplay_xg'

# API
TEAMS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/teams'
PLAYERS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/player'
GAMES_API_URL: Final[str] = 'https://www.nationalleague.ch/api/games/'
BASE_GAME_ID: Final[str] = '1105000'
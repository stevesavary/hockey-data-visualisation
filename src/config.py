from typing import Final

SEASON: Final[int] = 2027
DB_PATH: Final[str] = f'db/data_{SEASON}.db'
GAMES_PER_SEASON: Final[int] = 364

# Database tables names
class Tables:
    RAW_TEAM: Final[str] = 'raw_team'
    RAW_PLAYER: Final[str] = 'raw_player'
    RAW_GAME: Final[str] = 'raw_game'
    RAW_SHOT: Final[str] = 'raw_shot'
    RAW_GK_CHANGE: Final[str] = 'raw_gk_change'
    RAW_LINEUP: Final[str] = 'raw_lineup'
    PROCESSED_SHOT: Final[str] = 'processed_shot'
    TEAM_STATS: Final[str] = 'processed_team_stat'
    PLAYER_STATS: Final[str] = 'processed_player_stat'
    PROCESSED_GAME: Final[str] = 'processed_game'
    XG_STANDINGS: Final[str] = 'processed_xg_standing'
    SHOTS_BREAKDOWN: Final[str] = 'processed_shots_breakdown'
    POWERPLAY_XG: Final[str] = 'processed_powerplay_xg'

# API
TEAMS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/teams'
PLAYERS_API_URL: Final[str] = 'https://www.nationalleague.ch/api/player'
GAMES_API_URL: Final[str] = 'https://www.nationalleague.ch/api/games/'
BASE_GAME_ID: Final[str] = '1105000'
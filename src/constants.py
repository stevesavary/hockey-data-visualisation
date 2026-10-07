from typing import Final

SEASON: Final[int] = 2026
DB_PATH: Final[str] = f"db/data_{SEASON}.db"

TEAM_TABLE: Final[str] = "team"
PLAYER_TABLE: Final[str] = "player"
GAME_TABLE: Final[str] = "game"
SHOT_TABLE: Final[str] = "shot"
TEAM_STAT_TABLE: Final[str] = "team_stat"
PLAYER_STAT_TABLE: Final[str] = "player_stat"

TEAMS_API: Final[str] = "https://www.nationalleague.ch/api/teams"
PLAYERS_API: Final[str] = "https://www.nationalleague.ch/api/player"
GAMES_API: Final[str] = "https://www.nationalleague.ch/api/games/"
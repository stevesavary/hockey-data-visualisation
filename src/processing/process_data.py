from db_manager import SQLConnectionManager, DataFrameStore
from config import TEAM_STAT_TABLE, PLAYER_STAT_TABLE
from .get_xg import get_xg


def process_team_stat(connection_manager: SQLConnectionManager):
    query = f"""
        CREATE TABLE IF NOT EXISTS {TEAM_STAT_TABLE} AS
        SELECT 
            team.team_id, 
            team.short_name, 
            SUM(gf) AS gf, 
            SUM(ga) AS ga, 
            SUM(xgf) AS xgf, 
            SUM(xga) AS xga 
        FROM team INNER JOIN(
            SELECT home_team_id AS team_id, home_score AS gf, away_score AS ga, home_xg as xgf, away_xg AS xga FROM game
            UNION ALL
            SELECT away_team_id AS team_id, away_score AS gf, home_score AS ga, away_xg as xgf, home_xg AS xga FROM game
        ) all_score ON team.team_id=all_score.team_id
        GROUP BY team.team_id;
    """
    with connection_manager.get_connection() as conn:
        conn.cursor().execute(f"DROP TABLE IF EXISTS {TEAM_STAT_TABLE};")
        conn.cursor().execute(query)


def process_player_stat(connection_manager: SQLConnectionManager):
    query = f"""
        CREATE TABLE IF NOT EXISTS {PLAYER_STAT_TABLE} AS
        SELECT
            player.player_id,
            player.first_name, 
            player.last_name, 
            player.position,
            COUNT(CASE WHEN type='GOAL' THEN 1 END) AS g,
            SUM(xG) AS xg,
            SUM(xg_calc) as xg_calc
        FROM player INNER JOIN shot ON player.player_id=shot.player_id 
        GROUP BY player.player_id;
    """
    with connection_manager.get_connection() as conn:
        conn.cursor().execute(f"DROP TABLE IF EXISTS {PLAYER_STAT_TABLE};")
        conn.cursor().execute(query)


def process_data(connection_manager: SQLConnectionManager, dfs: DataFrameStore):
    get_xg(dfs)
    process_player_stat(connection_manager)
    process_team_stat(connection_manager)
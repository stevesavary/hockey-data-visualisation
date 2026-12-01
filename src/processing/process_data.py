from db_manager import SQLConnectionManager, DataFrameStore
from config import Tables
from .xg_calculator import XgCalculator


def create_table_from_query(connection_manager: SQLConnectionManager, table_name: str, query: str) -> None:
    with connection_manager.get_connection() as conn:
        conn.cursor().execute(f'DROP TABLE IF EXISTS {table_name};')
        conn.cursor().execute(f'CREATE TABLE IF NOT EXISTS {table_name} AS {query};') 


def process_team_stat(connection_manager: SQLConnectionManager):
    query ="""
        SELECT 
            game.game_id, 
            home_team_id, 
            away_team_id, 
            home_score, 
            away_score, 
            is_overtime, 
            home_xg,
            away_xg
        FROM game
        INNER JOIN (
            SELECT game_id, team_id, SUM(xg) AS home_xg FROM shot GROUP BY shot.game_id, shot.team_id
        ) game_home_xg ON game.game_id=game_home_xg.game_id AND game.home_team_id=game_home_xg.team_id
        INNER JOIN (
            SELECT game_id, team_id, SUM(xg) AS away_xg FROM shot GROUP BY shot.game_id, shot.team_id
        ) game_away_xg ON game.game_id=game_away_xg.game_id AND game.away_team_id=game_away_xg.team_id
    """
    create_table_from_query(connection_manager, Tables.GAME_XG_TABLE, query)

    query = """
        SELECT 
            team.team_id, 
            team.short_name, 
            COUNT(team.team_id) AS gp,
            SUM(gf) AS gf, 
            SUM(ga) AS ga, 
            SUM(xgf) AS xgf, 
            SUM(xga) AS xga 
        FROM team INNER JOIN(
            SELECT home_team_id AS team_id, home_score AS gf, away_score AS ga, home_xg AS xgf, away_xg AS xga FROM game_xg
            UNION ALL
            SELECT away_team_id AS team_id, away_score AS gf, home_score AS ga, away_xg AS xgf, home_xg AS xga FROM game_xg
        ) all_score ON team.team_id=all_score.team_id
        GROUP BY team.team_id
    """
    create_table_from_query(connection_manager, Tables.TEAM_STAT_TABLE, query)


def process_player_stat(connection_manager: SQLConnectionManager):
    query = """
        SELECT
            player.player_id,
            player.first_name, 
            player.last_name, 
            player.position,
            COUNT(CASE WHEN type='GOAL' THEN 1 END) AS g,
            SUM(xG) AS xg
        FROM player INNER JOIN shot ON player.player_id=shot.player_id 
        GROUP BY player.player_id
    """
    create_table_from_query(connection_manager, Tables.PLAYER_STAT_TABLE, query)


def process_data(connection_manager: SQLConnectionManager, df_store: DataFrameStore):
    print('Calculating expected goals')
    xg_calc = XgCalculator(df_store)
    xg_calc.calculate_xg()

    print('Processing player stats')
    process_player_stat(connection_manager)
    
    print('Processing team stats')
    process_team_stat(connection_manager)
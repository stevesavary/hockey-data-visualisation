from db_manager import SQLConnectionManager


def process_player_stat(connection_manager: SQLConnectionManager):
    query = """
        CREATE TABLE IF NOT EXISTS player_stat AS
        SELECT
            player.player_id,
            first_name, 
            last_name, 
            COUNT(CASE WHEN type='GOAL' THEN 1 END) AS g,
            SUM(xG) AS xg
        FROM player INNER JOIN shot ON player.player_id=shot.player_id 
        GROUP BY player.player_id;
    """
    with connection_manager.get_connection() as conn:
        conn.cursor().execute("DROP TABLE IF EXISTS player_stat;")
        conn.cursor().execute(query)


def process_data(connection_manager: SQLConnectionManager):
    process_player_stat(connection_manager)

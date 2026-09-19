from db_manager import SQLConnectionManager


def process_player_stat(connection_manager: SQLConnectionManager):
    query = """
        CREATE TABLE IF NOT EXISTS player_stat AS
        SELECT 
            firstName, 
            lastName, 
            COUNT(CASE WHEN type='GOAL' THEN 1 END) AS G,
            SUM(xG) AS xG
        FROM player INNER JOIN shot ON player.playerId=shot.pid 
        GROUP BY player.playerId;
    """
    with connection_manager.get_connection() as conn:
        conn.cursor().execute("DROP TABLE IF EXISTS player_stat;")
        conn.cursor().execute(query)


def process_data(connection_manager: SQLConnectionManager):
    process_player_stat(connection_manager)

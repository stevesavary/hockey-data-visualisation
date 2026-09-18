from scraping import scrap_teams, scrap_players
from db_manager import SQLConnectionManager, DataFrameStore


TEAMS_API = "https://www.nationalleague.ch/api/teams"
PLAYERS_API = "https://www.nationalleague.ch/api/player"
DB_PATH = 'db/data_2027.db'


def main():
    df = scrap_teams(TEAMS_API)
    connection_manager = SQLConnectionManager(DB_PATH)
    dfs = DataFrameStore(connection_manager)
    dfs.save_data(df, "team")

    df = scrap_players(PLAYERS_API)
    connection_manager = SQLConnectionManager(DB_PATH)
    dfs = DataFrameStore(connection_manager)
    dfs.save_data(df, "player")


if __name__ == '__main__':
    main()
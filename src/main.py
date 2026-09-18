from scraping import scrap_teams
from db_manager import SQLConnectionManager, DataFrameStore


TEAMS_API = "https://www.nationalleague.ch/api/teams"
DB_PATH = 'db/data_2027.db'


def main():
    df = scrap_teams(TEAMS_API)
    print(df)
    connection_manager = SQLConnectionManager(DB_PATH)
    dfs = DataFrameStore(connection_manager)
    dfs.save_data(df, "team")


if __name__ == '__main__':
    main()
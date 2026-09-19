from data_collection import get_data
from db_manager import SQLConnectionManager, DataFrameStore


DB_PATH = 'db/data_2027.db'


def main():
    connection_manager = SQLConnectionManager(DB_PATH)
    dfs = DataFrameStore(connection_manager)
    get_data(dfs)


if __name__ == '__main__':
    main()
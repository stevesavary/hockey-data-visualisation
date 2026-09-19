from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import get_data
from processing import process_data


DB_PATH = 'db/data_2027.db'


def main():
    connection_manager = SQLConnectionManager(DB_PATH)
    dfs = DataFrameStore(connection_manager)

    #get_data(dfs)
    process_data(connection_manager)



if __name__ == '__main__':
    main()
from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import get_data
from processing import process_data
from display import show_data
import constants as const


def main():
    connection_manager = SQLConnectionManager(const.DB_PATH)
    dfs = DataFrameStore(connection_manager)

    #get_data(dfs)
    process_data(connection_manager, dfs)
    show_data(dfs)


if __name__ == '__main__':
    main()
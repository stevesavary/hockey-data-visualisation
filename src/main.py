import sys

from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import ingest_data, data_in_db
from processing import process_data
from display import show_data
from config import DB_PATH


def main():
    connection_manager = SQLConnectionManager(DB_PATH)
    df_store = DataFrameStore(connection_manager)

    data_available_in_db = data_in_db(df_store)

    get_from_api = '--api' in sys.argv or not data_available_in_db

    if get_from_api:
        ingest_data(df_store)
    process_data(connection_manager, df_store)
    show_data(df_store)


if __name__ == '__main__':
    main()
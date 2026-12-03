import sys
import streamlit as st

from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import DataIngestor
from data_processing import DataProcessor
from display_queries import DisplayData
from ui import UI
from config import DB_PATH


@st.cache_resource
def init_app(db_path: str) -> DataFrameStore:
    connection_manager = SQLConnectionManager(db_path)
    df_store = DataFrameStore(connection_manager)

    data_available_in_db = DataIngestor.data_in_db(df_store)
    get_from_api = '--api' in sys.argv or not data_available_in_db

    if get_from_api:
        data_ingestor = DataIngestor(df_store)
        data_ingestor.get_data_from_api()
    
    data_processor = DataProcessor(connection_manager, df_store)
    data_processor.generate_tables()

    return df_store


def main():
    df_store = init_app(DB_PATH)

    display_data = DisplayData(df_store)
    ui = UI(display_data)
    ui.show()


if __name__ == '__main__':
    main()
import sys
import streamlit as st

from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import DataIngestor
from data_processing import DataProcessor
from display_queries import DisplayData
from ui import UI
from config import DB_PATH

st.markdown(
    """
    <style>
    /* Reduce padding at the top and use full width */
    .block-container {
        padding-top: 0.8rem !important;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 100% !important;
    }
    [data-testid="stSidebar"] {
        min-width: 180px;
        max-width: 180px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


@st.cache_resource
def init_app(db_path: str) -> DataFrameStore:
    connection_manager = SQLConnectionManager(db_path)
    df_store = DataFrameStore(connection_manager)

    raw_data_available_in_db = DataIngestor.raw_data_in_db(df_store)
    processed_data_available_in_db = DataProcessor.processed_data_in_db(df_store)
    
    get_from_api = '--api' in sys.argv or not raw_data_available_in_db
    process = '--process' in sys.argv or not processed_data_available_in_db or get_from_api

    if get_from_api:
        data_ingestor = DataIngestor(df_store)
        data_ingestor.get_data_from_api()

    if process:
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
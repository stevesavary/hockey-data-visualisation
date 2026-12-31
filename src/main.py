import sys
import streamlit as st

from db_manager import SQLConnectionManager, DataFrameStore
from data_collection import DataIngestor
from data_processing import DataProcessor
from display_data_repo import DisplayDataRepo
from ui import UI
from config import get_db_path, DEFAULT_SEASON

SEASON = st.session_state['season'] if 'season' in st.session_state else DEFAULT_SEASON
        

st.markdown(
    f"""
    <style>
    /* Reduce padding at the top and use full width */
    .block-container {{
        padding-top: 4rem !important;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 100% !important;
    }}
    header[data-testid="stHeader"]::before {{
        content: 'National League xG Statistics - {SEASON-1}-{SEASON-2000} Season';
        position: absolute;
        left: 50%;
        transform: translateX(-50%);
        top: 0rem;
        font-size: 2.5rem;
        font-weight: 600;
        color: var(--text-color);
        white-space: nowrap;
    }}
    /* Set the sidebar width */
    [data-testid="stSidebar"] {{
        min-width: 180px;
        max-width: 180px;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


@st.cache_resource
def init_app(season: int) -> DataFrameStore:
    db_path = get_db_path(st.session_state['season'])

    connection_manager = SQLConnectionManager(db_path)
    df_store = DataFrameStore(connection_manager)

    raw_data_available_in_db = DataIngestor.raw_data_in_db(df_store)
    processed_data_available_in_db = DataProcessor.processed_data_in_db(df_store)

    download_all = '--get-all' in sys.argv or not raw_data_available_in_db
    update = '--update' in sys.argv
    get_from_api = download_all or update
    process = '--process' in sys.argv or not processed_data_available_in_db or get_from_api

    if get_from_api:
        data_ingestor = DataIngestor(df_store, season)
        data_ingestor.get_data_from_api(download_all)

    if process:
        data_processor = DataProcessor(connection_manager, df_store)
        data_processor.generate_tables(season)

    return df_store


def main():
    if 'season' not in st.session_state:
        st.session_state['season'] = DEFAULT_SEASON

    season = st.session_state['season']
    df_store = init_app(season)

    display_data_repo = DisplayDataRepo(df_store)
    ui = UI(display_data_repo)
    ui.show()


if __name__ == '__main__':
    main()
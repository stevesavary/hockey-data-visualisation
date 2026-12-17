import re
import sqlite3
import pandas as pd

from db_manager import SQLConnectionManager


MAX_SQLITE_PARAMS = 32766 # How many dataframe columns SQLite can store in a single chunk


"""
Class that interfaces pandas dataframes with the database
"""
class DataFrameStore:
    def __init__(self, connection_manager: SQLConnectionManager):
        self.connection_manager = connection_manager


    """
    Validate that a table name countains only valid character to avoid SQL injections
    """
    @staticmethod
    def _validate_table_name(table_name: str) -> None:
        if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', table_name):
            raise ValueError(f'Invalid table name: {table_name}')


    """
    Stores a pandas dataframe into an SQL table
    """
    def save_data(self, df: pd.DataFrame, table_name: str, replace: bool=True) -> None:
        # if len(df.columns) == 0:
        #     return
        
        self._validate_table_name(table_name)

        if_exists = 'replace' if replace else 'append'
        
        if len(df.columns) == 0:
            raise ValueError('Cannot save a DataFrame without columns.')

        chunksize = min(MAX_SQLITE_PARAMS // len(df.columns), 1000)

        with self.connection_manager.get_connection() as conn:
            df.to_sql(
                name=table_name,
                con=conn,
                if_exists=if_exists,
                index=False,
                chunksize=chunksize,
                method='multi'
            )


    """
    Loads the result of an SQL query into a pandas dataframe
    """
    def load_data(self, query: str) -> pd.DataFrame:
        with self.connection_manager.get_connection() as conn:
            df = pd.read_sql_query(query, con=conn)

        return df


    """
    Returns a boolean that indicates whether a table exists and contains data
    """
    def table_has_data(self, table_name: str) -> bool:
        self._validate_table_name(table_name)
        
        # Query to check whether the table exists
        exists_query = 'SELECT name FROM sqlite_master WHERE type="table" AND name=?;'
        
        # Query to check whether the table contains data
        data_query = f'SELECT 1 FROM [{table_name}] LIMIT 1;'

        with self.connection_manager.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute(exists_query, (table_name,))
            if cursor.fetchone() is None:
                return False
            
            cursor.execute(data_query)
            return cursor.fetchone() is not None
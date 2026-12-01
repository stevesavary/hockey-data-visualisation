from typing import TYPE_CHECKING

from config import Tables

if TYPE_CHECKING:
    import pandas as pd
    from db_manager import DataFrameStore


class DisplayData:
    def __init__(self, df_store: DataFrameStore) -> None:
        self._df_store = df_store


    def get_team_data(self) -> pd.DataFrame:
        query = f"""
            SELECT 
                short_name, gp,
                gf, xgf, gf-xgf AS gfvsx,
                ga, xga, ga-xga AS gavsx,
                gf-ga AS diff, xgf-xga AS xdiff, (gf-ga)-(xgf-xga) AS diffvsx
            FROM {Tables.TEAM_STAT_TABLE}
        """
        return self._df_store.load_data(query)


    def get_player_data(self) -> pd.DataFrame:
        query = f"""
            SELECT 
                first_name, last_name, position,
                g, xg, g-xg AS gvsxg
            FROM {Tables.PLAYER_STAT_TABLE}
        """
        return self._df_store.load_data(query)
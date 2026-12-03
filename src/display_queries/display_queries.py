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
                name, short_name, gp,
                gf, xgf, gf-xgf AS gfvsx,
                ga, xga, ga-xga AS gavsx,
                gf-ga AS diff, xgf-xga AS xdiff, (gf-ga)-(xgf-xga) AS diffvsx
            FROM {Tables.TEAM_STAT}
            ORDER BY name
        """
        return self._df_store.load_data(query)


    def get_xg_standing(self) -> pd.DataFrame:
        query = f"""
            SELECT
                name,
                w + l AS gp, w, l,
                xgf, xga, xgf-xga AS diff
            FROM {Tables.XG_STANDING}
            ORDER BY w DESC, diff DESC
        """
        return self._df_store.load_data(query)


    def get_player_data(self) -> pd.DataFrame:
        query = f"""
            SELECT 
                first_name, last_name, position,
                g, xg, g-xg AS gvsxg
            FROM {Tables.PLAYER_STAT}
        """
        return self._df_store.load_data(query)
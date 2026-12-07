from typing import TYPE_CHECKING
import streamlit as st

from config import Tables

if TYPE_CHECKING:
    import pandas as pd
    from db_manager import DataFrameStore


class DisplayData:
    def __init__(self, df_store: DataFrameStore) -> None:
        self._df_store = df_store


    @st.cache_data
    def get_shot_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT
                posX, posY, sit, xg
            FROM shot
            WHERE type != "BLOCK"
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_team_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT 
                name, short_name, gp,
                gf, xgf, gf-xgf AS gfvsx,
                ga, xga, ga-xga AS gavsx,
                gf-ga AS diff, xgf-xga AS xdiff, (gf-ga)-(xgf-xga) AS diffvsx
            FROM {Tables.TEAM_STAT}
            ORDER BY name
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_xg_standing(_self) -> pd.DataFrame:
        query = f"""
            SELECT
                name,
                w + l AS gp, w, l,
                xgf, xga, xgf-xga AS diff
            FROM {Tables.XG_STANDING}
            ORDER BY w DESC, diff DESC
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_player_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT 
                first_name || " " || last_name AS name, position,
                g, xg, g-xg AS diff,
                esg, esxg, esg-esxg AS esdiff,
                ppg, ppxg, ppg-ppxg AS ppdiff,
                shg, shxg, shg-shxg AS shdiff,
                100*esxg / NULLIF(xg, 0) AS espct,
                100*ppxg / NULLIF(xg, 0) AS pppct,
                100*shxg / NULLIF(xg, 0) AS shpct
            FROM {Tables.PLAYER_STAT}
            ORDER BY diff DESC
        """
        return _self._df_store.load_data(query)
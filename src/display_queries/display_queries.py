from typing import TYPE_CHECKING
import streamlit as st

from config import Tables

if TYPE_CHECKING:
    import pandas as pd
    from db_manager import DataFrameStore


"""
Class that provides the datasets required by the UI
"""
class DisplayData:
    def __init__(self, df_store: DataFrameStore) -> None:
        self._df_store = df_store


    @st.cache_data
    def get_shot_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT
                team_id, distance, posX, posY, sit, xg, type
            FROM {Tables.PROCESSED_SHOT}
            WHERE is_en = 0 
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_shot_breakdown(_self) -> pd.DataFrame:
        query = f"""
            SELECT
                team_id,
                sit,
                location,
                shots,
                miss,
                saves,
                posts,
                goals,
                xg,
                goals-xg AS goals_above_xg,
                100.0 * goals / NULLIF(shots, 0) AS shooting_pct,
                100.0 * xg / NULLIF(shots, 0) AS xg_per_100_shot
            FROM {Tables.SHOTS_BREAKDOWN}
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_team_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT 
                team_id, name, short_name, gp, sf, 
                gf, xgf, gf-xgf AS gfvsx,
                ga, xga, ga-xga AS gavsx,
                gf-ga AS diff, xgf-xga AS xdiff, (gf-ga)-(xgf-xga) AS diffvsx,
                xgf / NULLIF(gp, 0) AS xgf_per_game, xga / NULLIF(gp, 0) AS xga_per_game,
                sf / NULLIF(gp, 0) AS shot_per_game, 100*xgf / NULLIF(sf, 0) AS xg_per_shot
            FROM {Tables.TEAM_STATS}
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
            FROM {Tables.XG_STANDINGS}
            ORDER BY w DESC, gp, diff DESC
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_player_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT 
                first_name || " " || last_name AS name, position,
                shots, gp, g, xg, g-xg AS diff,
                esg, esxg, esg-esxg AS esdiff,
                ppg, ppxg, ppg-ppxg AS ppdiff,
                shg, shxg, shg-shxg AS shdiff,
                COALESCE(100*esxg / NULLIF(xg, 0), 0) AS espct,
                COALESCE(100*ppxg / NULLIF(xg, 0), 0) AS pppct,
                COALESCE(100*shxg / NULLIF(xg, 0), 0) AS shpct,
                CAST(shots AS FLOAT) / NULLIF(gp, 0) AS shots_per_game,
                100*xg / NULLIF(shots, 0) AS xg_per_shot
            FROM {Tables.PLAYER_STATS}
            ORDER BY diff DESC
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_power_play_data(_self) -> pd.DataFrame:
        query = f"""
            SELECT
                name, short_name,
                pp_xg_for, pp_xg_against,
                pp_time_for, pp_time_against,
                pp_time_for / NULLIF(pp_xg_for, 0) AS time_per_xg_for,
                pp_time_against / NULLIF(pp_xg_against, 0) AS time_per_xg_against,
                3600 * pp_xg_for / NULLIF(pp_time_for, 0) AS xg_for_per_60_min,
                3600 * pp_xg_against / NULLIF(pp_time_against, 0) AS xg_against_per_60_min
            FROM {Tables.POWERPLAY_XG}
        """
        return _self._df_store.load_data(query)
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
        """
        return _self._df_store.load_data(query)


    @st.cache_data
    def get_shot_breakdown(_self) -> pd.DataFrame:
        query = """
            WITH shot_data AS (
                SELECT
                    type,
                    sit,
                    xG,
                    CASE
                        WHEN posYToGoal BETWEEN 16 AND 18.5 THEN 'BL'
                        WHEN posYToGoal BETWEEN 0 AND 6 AND posXToGoal BETWEEN -2.5 AND 2.5 THEN 'LS'
                        WHEN posYToGoal BETWEEN 6 AND 10.5 AND posXToGoal BETWEEN -7 AND 7 THEN 'HS'
                        ELSE 'OTHER'
                    END AS pos
                FROM shot
            ),
            aggregated AS (
                SELECT
                    'total' AS shotType,
                    COUNT(*) AS shots,
                    SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                    SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                    SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                    SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                    SUM(xG) AS xg
                FROM shot_data
                UNION ALL
                SELECT
                    CASE
                        WHEN sit = 'EQ' THEN 'Even Strength'
                        WHEN sit = 'PP' THEN 'Power Play'
                        WHEN sit = 'PK' THEN 'Shorthanded'
                    END AS shotType,
                    COUNT(*) AS shots,
                    SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                    SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                    SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                    SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                    SUM(xG) AS xg
                FROM shot_data
                GROUP BY shotType
                UNION ALL
                SELECT
                    CASE
                        WHEN pos = 'BL' THEN 'Blue Line'
                        WHEN pos = 'LS' THEN 'Low Slot'
                        WHEN pos = 'HS' THEN 'High Slot'
                        ELSE 'Other Locations'
                    END AS shotType,
                    COUNT(*) AS shots,
                    SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                    SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                    SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                    SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                    SUM(xG) AS xg
                FROM shot_data
                GROUP BY shotType
            )
            SELECT
                shotType,
                shots,
                miss,
                saves,
                posts,
                goals,
                xg,
                100.0 * goals / NULLIF(shots, 0) AS shooting_pct,
                100.0 * xg / NULLIF(shots, 0) AS xg_per_100_shot,
                goals-xg AS goals_above_xg
                FROM aggregated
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
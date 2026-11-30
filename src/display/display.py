from typing import TYPE_CHECKING

import pandas as pd
from config import TEAM_STAT_TABLE, PLAYER_STAT_TABLE
from .render import render_header, render_team_stats, render_player_stats

if TYPE_CHECKING:
    from db_manager import DataFrameStore


def get_team_data(df_store: DataFrameStore) -> pd.DataFrame:
    query = f"""
        SELECT 
            short_name, 
            gf, xgf, gf-xgf AS gfvsx,
            ga, xga, ga-xga AS gavsx,
            gf-ga AS diff, xgf-xga AS xdiff, (gf-ga)-(xgf-xga) AS diffvsx
        FROM {TEAM_STAT_TABLE}
    """
    return df_store.load_data(query)


def get_player_data(df_store: DataFrameStore) -> pd.DataFrame:
    query = f"""
        SELECT 
            first_name, last_name, position,
            g, xg, g-xg AS gvsxg,
            xg_calc, g-xg_calc as gvxgc,
            xg_calc-xg as diff
        FROM {PLAYER_STAT_TABLE}
    """
    return df_store.load_data(query)


def show_data(df_store: DataFrameStore):
    df_team = get_team_data(df_store)
    df_player = get_player_data(df_store)

    render_header()
    render_team_stats(df_team)
    render_player_stats(df_player)
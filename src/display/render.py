import streamlit as st
import pandas as pd
import constants as const


def render_header():
    st.markdown(
        f"<h1 style='text-align: center;'>NL xG Statistics - {const.SEASON-1}/{const.SEASON} Season</h1>", 
        unsafe_allow_html=True
    )


def render_team_stats(df_team_stats: pd.DataFrame):
    st.write('Teams xG Stats')
    st.dataframe(
        df_team_stats.sort_values(
            by="short_name"
        ), 
        height="content",
        hide_index=True
    )


def render_player_stats(df_player_stats: pd.DataFrame):
    st.write('Players xG Stats')
    st.dataframe(
        df_player_stats.sort_values(
            by="gvsxg",
            ascending=False
        ),
        hide_index=True
    )   
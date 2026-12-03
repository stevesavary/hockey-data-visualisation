import streamlit as st
import pandas as pd


def team_stats(df_team_stats: pd.DataFrame):
    st.write('Teams xG Stats')
    st.dataframe(
        df_team_stats.sort_values(
            by="short_name"
        ), 
        height="content",
        hide_index=True
    )


def player_stats(df_player_stats: pd.DataFrame):
    st.write('Players xG Stats')
    st.dataframe(
        df_player_stats.sort_values(
            by="gvsxg",
            ascending=False
        ),
        hide_index=True
    )   
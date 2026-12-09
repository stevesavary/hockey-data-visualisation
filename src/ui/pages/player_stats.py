import streamlit as st

from .page import Page
from .. import components


"""
Page that displays player statistics
"""
class PlayerStats(Page):
    def get_title(self) -> str:
        return 'Player Statistics'

    
    def render(self) -> None:
        df_player_xg = self._display_data.get_player_data()

        main_col, right_pad = st.columns([4, 2])

        with main_col:
            st.markdown('<h5 style="text-align: center;">Actual Goals vs Expected Goals for Every Player</h5>', unsafe_allow_html=True)
            components.player_scatterplot(
                df_player_xg['xg'], 
                df_player_xg['g'], 
                df_player_xg['name'],
                x_label='Expected Goals', 
                y_label='Actual Goals'
            )

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            st.markdown('<h6>Actual Goals vs Expected Goals</h6>', unsafe_allow_html=True)

            situation_fields = {
                'Total': ['g', 'xg', 'diff'],
                'Even Strength': ['esg', 'esxg', 'esdiff'],
                'Power Play': ['ppg', 'ppxg', 'ppdiff'],
                'Short Handed': ['shg', 'shxg', 'shdiff']
            }
            situation = st.segmented_control(
                'Situation Selection',
                options=list(situation_fields.keys()),
                default='Total',
                required=True,
                label_visibility='collapsed'
            )
            
            df_display = df_player_xg[['name', 'position'] + situation_fields[situation]]
            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=100),
                situation_fields[situation][0]: st.column_config.NumberColumn(label='Actual Goals', width=100),
                situation_fields[situation][1]: st.column_config.NumberColumn(label='Expected Goals', width=100),
                situation_fields[situation][2]: st.column_config.NumberColumn(label='G-xG', width=100),
            }
            components.player_dataframe(df_display, 'xgtot', column_config=column_config)

        with right_col:
            st.markdown('<h6>Expected Goals by Situation Breakdown</h6>', unsafe_allow_html=True)
            st.write('')
            st.write('')
            st.write('')

            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=90),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'espct': st.column_config.NumberColumn(label='ES xG %', width=70),
                'pppct': st.column_config.NumberColumn(label='PP xG %', width=70),
                'shpct': st.column_config.NumberColumn(label='SH xG %', width=70),
            }
            df_display = df_player_xg[['name', 'position', 'xg', 'espct', 'pppct', 'shpct']]
            components.player_dataframe(df_display, 'xgpct', column_config=column_config)
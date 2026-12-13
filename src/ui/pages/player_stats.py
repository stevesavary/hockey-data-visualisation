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
        self.get_data()
        self.get_components()
        self.render_layout()


    def get_data(self) -> None:
        self.df_player_xg = self._display_data.get_player_data()


    def get_components(self) -> None:
        self.player_scatterplot = components.player_scatterplot(
            self.df_player_xg['xg'], 
            self.df_player_xg['g'], 
            self.df_player_xg['name'],
            x_label='Expected Goals', 
            y_label='Actual Goals'
        )


    def situation_filter(self) -> list[str]:
        situation_fields = {
            None: ['g', 'xg', 'diff'],
            'EQ': ['esg', 'esxg', 'esdiff'],
            'PP': ['ppg', 'ppxg', 'ppdiff'],
            'PK': ['shg', 'shxg', 'shdiff']
        }
        situation = components.situation_filter('player_stats')    
        return situation_fields[situation]

    
    def render_layout(self) -> None:
        main_col, right_pad = st.columns([4, 2])

        with main_col:
            st.markdown('<h5 style="text-align: center;">Actual Goals vs Expected Goals for Every Player</h5>', unsafe_allow_html=True)
            st.pyplot(self.player_scatterplot)

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            st.markdown('<h6>Actual Goals vs Expected Goals</h6>', unsafe_allow_html=True)

            situation_fields = self.situation_filter()
            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=100),
                situation_fields[0]: st.column_config.NumberColumn(label='Actual Goals', width=100),
                situation_fields[1]: st.column_config.NumberColumn(label='Expected Goals', width=100),
                situation_fields[2]: st.column_config.NumberColumn(label='G-xG', width=100),
            }
            components.player_dataframe(
                df=self.df_player_xg,
                fields=['name', 'position'] + situation_fields,
                key='xgtot', 
                column_config=column_config
            )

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
            components.player_dataframe(
                df=self.df_player_xg, 
                fields=['name', 'position', 'xg', 'espct', 'pppct', 'shpct'], 
                key='xgpct', 
                column_config=column_config
            )
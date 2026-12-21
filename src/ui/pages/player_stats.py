import streamlit as st
import numpy as np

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
        self.render_filters()
        self.get_components()
        self.render_layout()


    def get_data(self) -> None:
        self.team_dict = self._display_data_repo.get_team_data().set_index('name')['team_id'].to_dict()
        self.df_player_xg_total = self._display_data_repo.get_player_xg_total()


    def get_components(self) -> None:
        self.g_vs_xg_scatterplot = components.player_scatterplot(
            x=self.df_player_xg_total['xg'], 
            y=self.df_player_xg_total['g'], 
            labels=self.df_player_xg_total['name'],
            show_x_y_line=True,
            x_label='Expected Goals', 
            y_label='Actual Goals'
        )
        self.s_vs_xg_scatterplot = components.player_scatterplot(
            x=self.df_player_xg_total['shots_per_game'], 
            y=self.df_player_xg_total['xg_per_shot'], 
            labels=self.df_player_xg_total['name'],
            show_x_y_line=False,
            x_label='Shots per Game', 
            y_label='Expected Goals per 100 shots'
        )


    def apply_filter(self, team_filter: str | None, strength_filter: str | None) -> None:
        # Apply team filter
        if team_filter is not None:
            self.df_player_xg_total = self.df_player_xg_total[self.df_player_xg_total['team_id'] == team_filter]
        else:
            self.df_player_xg_total = self.df_player_xg_total.groupby(['name', 'position'], as_index=False).sum(numeric_only=True)

        # Create strength breakdown dataframe before applying strength filter since it wouldn't make sense to filter it by strength
        self.df_strength_breakdown = self.df_player_xg_total.copy()
        self.df_strength_breakdown['espct'] = (100 * self.df_player_xg_total['esxg'] / self.df_player_xg_total['xg'].replace(0, np.nan)).fillna(0)
        self.df_strength_breakdown['pppct'] = (100 * self.df_player_xg_total['ppxg'] / self.df_player_xg_total['xg'].replace(0, np.nan)).fillna(0)
        self.df_strength_breakdown['shpct'] = (100 * self.df_player_xg_total['shxg'] / self.df_player_xg_total['xg'].replace(0, np.nan)).fillna(0)
        self.df_strength_breakdown = self.df_strength_breakdown.sort_values(by='xg', ascending=False)

        # Use strength filter to move goal, xg and difference values to the g, xg and diff columns
        strength_fields = {
            None: ['g', 'xg', 'diff'],
            'EQ': ['esg', 'esxg', 'esdiff'],
            'PP': ['ppg', 'ppxg', 'ppdiff'],
            'PK': ['shg', 'shxg', 'shdiff']
        }
        g_field, xg_field, diff_field = strength_fields[strength_filter]
        self.df_player_xg_total['g'] = self.df_player_xg_total[g_field]
        self.df_player_xg_total['xg'] = self.df_player_xg_total[xg_field]
        self.df_player_xg_total['diff'] = self.df_player_xg_total[diff_field]

        # Create the shots per game and xg per shots columns
        self.df_player_xg_total['shots_per_game'] = (self.df_player_xg_total['shots'] / self.df_player_xg_total['gp'].replace(0, np.nan)).fillna(0)
        self.df_player_xg_total['xg_per_shot'] = (100 * self.df_player_xg_total['xg'] / self.df_player_xg_total['shots'].replace(0, np.nan)).fillna(0)
        self.df_player_xg_total = self.df_player_xg_total.sort_values(by='diff', ascending=False)


    def render_filters(self) -> None:
        left_filter, right_filter = st.columns([1,7])

        with left_filter:
            # Team filter
            team_filter = components.dropdown_filter(self.team_dict, 'All Teams', 150, 'team_filter')

        with right_filter:
            # Strength filter
            strength_filter = components.strength_filter('strength_filter')

        st.write('')
        self.apply_filter(team_filter, strength_filter)

    
    def render_layout(self) -> None:
        left_col, right_col = st.columns([1, 1])

        with left_col:
            # Actual Goals vs Expected Goals Scatter Plot
            st.markdown('<h5 style="text-align: center;">Actual Goals vs Expected Goals for Every Player</h5>', unsafe_allow_html=True)
            st.pyplot(self.g_vs_xg_scatterplot)

        with right_col:
            # Shots vs xG Scatter Plot
            st.markdown('<h5 style="text-align: center;">Shots per Game vs Expected Goals per 100 Shot</h5>', unsafe_allow_html=True)
            st.pyplot(self.s_vs_xg_scatterplot)

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            # Goal vs Expected Goals Dataframe
            st.markdown('<h6>Actual Goals vs Expected Goals</h6>', unsafe_allow_html=True)

            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=100),
                'gp': st.column_config.TextColumn(label='Games', width=100),
                'g': st.column_config.NumberColumn(label='Actual Goals', width=100),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'diff': st.column_config.NumberColumn(label='G-xG', width=100),
            }
            components.player_dataframe(
                df=self.df_player_xg_total,
                fields=['name', 'position', 'gp', 'g', 'xg', 'diff'],
                key='xgtot', 
                column_config=column_config
            )

        with right_col:
            # Expected Goals by Strength Situations Breakdown
            st.markdown('<h6>Expected Goals by Strength Breakdown</h6>', unsafe_allow_html=True)

            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=90),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'espct': st.column_config.NumberColumn(label='ES xG %', width=70),
                'pppct': st.column_config.NumberColumn(label='PP xG %', width=70),
                'shpct': st.column_config.NumberColumn(label='SH xG %', width=70),
            }
            components.player_dataframe(
                df=self.df_strength_breakdown, 
                fields=['name', 'position', 'xg', 'espct', 'pppct', 'shpct'], 
                key='xgpct', 
                column_config=column_config
            )
import streamlit as st

from .page import Page
from .. import components


"""
Page that displays team statistics
"""
class TeamStats(Page):
    def get_title(self) -> str:
        return 'Team Statistics'


    def render(self) -> None:
        df_team_stats = self._display_data.get_team_data()

        left_col, right_col = st.columns([1, 1], gap='large')

        df_scatter_plot_data = df_team_stats.copy()
        df_scatter_plot_data['xgf_per_game'] = df_scatter_plot_data['xgf'] / df_scatter_plot_data['gp']
        df_scatter_plot_data['xga_per_game'] = df_scatter_plot_data['xga'] / df_scatter_plot_data['gp']
        df_scatter_plot_data['shot_per_game'] = df_scatter_plot_data['sf'] / df_scatter_plot_data['gp']
        df_scatter_plot_data['xg_per_shot'] = 100 * df_scatter_plot_data['xgf'] / df_scatter_plot_data['sf']
                
        with left_col:
            # Scatter plot xG for vs xG against
            st.markdown('<h5 style="text-align: center;">Expected Goals For vs Expected Goals Against</h5>', unsafe_allow_html=True)
            components.team_scatterplot(
                df_scatter_plot_data['xgf_per_game'], 
                df_scatter_plot_data['xga_per_game'], 
                df_scatter_plot_data['short_name'],
                x_label='xG For per game',
                y_label='xG Against per game'
            )

        with right_col:
            # Scatter plot shots per game vs xG per shot
            st.markdown('<h5 style="text-align: center;">Shots per Game vs Expected Goals per 100 Shot</h5>', unsafe_allow_html=True)

            components.team_scatterplot(
                df_scatter_plot_data['shot_per_game'], 
                df_scatter_plot_data['xg_per_shot'], 
                df_scatter_plot_data['short_name'],
                x_label='Shots per Game',
                y_label='Expected Goals per 100 Shot'
            )

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            # Expected goal difference bar chart
            df_bar_chart = df_team_stats.sort_values(by='xdiff')
            st.markdown('<h5 style="text-align: center;">Expected Goal Difference per Team</h5>', unsafe_allow_html=True)
            components.horizontal_bar_chart(df_bar_chart['name'], df_bar_chart['xdiff'])

        with right_col:
            # Exected goal difference vs Actual Goal difference slope plot
            df_connected_dot_plot = df_team_stats.sort_values(by='xdiff')
            st.markdown('<h5 style="text-align: center;">Actual Goal Difference vs Expected Goal Difference</h5>', unsafe_allow_html=True)
            components.connected_dot_plot(
                df_connected_dot_plot['name'], 
                df_connected_dot_plot['diff'], 
                df_connected_dot_plot['xdiff'],
                'Actual Goal Difference',
                'Expected Goal Difference'
            )


        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            column_config={
                'name': 'Team',
                'gp': 'Games',
                'gf': 'GF',
                'xgf': 'xGF',
                'gfvsx': 'GF-xGF',
                'ga': 'GA',
                'xga': 'xGA',
                'gavsx': 'GA-xGA',
                'diff': 'GD',
                'xdiff': 'xGD',
                'diffvsx': 'GD-xGD',
            }
            st.markdown('<h6>Actual Goals vs Expected Goals</h6>', unsafe_allow_html=True)
            components.dataframe(df_team_stats.drop(columns=['team_id', 'short_name', 'sf']), column_config=column_config)
            st.text('GF: Goals For\txGF: Expected Goals For\tGA: Goals Against\txGA: Expected Goals Against\nGD: Goal Difference\txGF: Expected Goal Difference')

        with right_col:
            column_config={
                'name': 'Team',
                'gp': 'Games',
                'w': 'Wins',
                'l': 'Losss',
                'xgf': 'Goals For',
                'xga': 'Goals Against',
                'diff': 'Goal Diff',
            }
            st.markdown('<h6>Expected Standings</h6>', unsafe_allow_html=True)
            components.dataframe(self._display_data.get_xg_standing(), column_config=column_config)
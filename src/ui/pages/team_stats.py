import streamlit as st

from .page import Page
from .. import components


"""
Page that displays team statistics
"""
class TeamStats(Page):
    def get_title(self) -> str:
        return 'Team Statistics'


    def get_data(self) -> None:
        df_team_stats = self._display_data_repo.get_team_data()
        self._df_xg_standing = self._display_data_repo.get_xg_standing()

        self._df_scatter_plot_data = df_team_stats[['xgf_per_game', 'xga_per_game', 'shot_per_game', 'xg_per_shot', 'short_name']]
        self._df_bar_chart = df_team_stats[['name', 'xdiff']].sort_values(by='xdiff')
        self._df_connected_dot_plot = df_team_stats[['name', 'diff', 'xdiff']].sort_values(by='xdiff')
        self._df_team_gf_ga = df_team_stats[
            ['name', 'gp', 'gf', 'xgf', 'gfvsx', 'ga', 'xga', 'gavsx', 'diff', 'xdiff', 'diffvsx']
        ].sort_values(by='name')


    def get_components(self) -> None:
        self._xg_scatter_plot = components.team_scatterplot(
            self._df_scatter_plot_data['xgf_per_game'], 
            self._df_scatter_plot_data['xga_per_game'], 
            self._df_scatter_plot_data['short_name'],
            x_label='xG For per game',
            y_label='xG Against per game'
        )
        self._shot_xg_scatter_plot = components.team_scatterplot(
            self._df_scatter_plot_data['shot_per_game'], 
            self._df_scatter_plot_data['xg_per_shot'], 
            self._df_scatter_plot_data['short_name'],
            x_label='Shots per Game',
            y_label='Expected Goals per 100 Shot'
        )
        self._xg_per_team_chart = components.horizontal_bar_chart(
            self._df_bar_chart['name'], 
            self._df_bar_chart['xdiff']
        )
        self._goal_diff_plot = components.connected_dot_plot(
            self._df_connected_dot_plot['name'], 
            self._df_connected_dot_plot['diff'], 
            self._df_connected_dot_plot['xdiff'],
            'Actual Goal Diff.',
            'Expected Goal Diff.'
        )


    def render_layout(self) -> None:
        left_col, right_col = st.columns([1, 1], gap='large')
                
        with left_col:
            # Scatter plot xG for vs xG against
            st.markdown('<h5 style="text-align: center;">Expected Goals For vs Expected Goals Against</h5>', unsafe_allow_html=True)
            st.pyplot(self._xg_scatter_plot, width='stretch')

        with right_col:
            # Scatter plot shots per game vs xG per shot
            st.markdown('<h5 style="text-align: center;">Shots per Game vs Expected Goals per 100 Shot</h5>', unsafe_allow_html=True)
            st.pyplot(self._shot_xg_scatter_plot, width='stretch')

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            # Expected goal difference bar chart
            st.markdown('<h5 style="text-align: center;">Expected Goal Difference per Team</h5>', unsafe_allow_html=True)
            st.pyplot(self._xg_per_team_chart)

        with right_col:
            # Exected goal difference vs Actual Goal difference slope plot
            st.markdown('<h5 style="text-align: center;">Actual Goal Difference vs Expected Goal Difference</h5>', unsafe_allow_html=True)
            st.pyplot(self._goal_diff_plot)

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=150),
                'gp': st.column_config.NumberColumn(label='Games', width=60),
                'gf': st.column_config.NumberColumn(label='GF', width=60),
                'xgf': st.column_config.NumberColumn(label='xGF', width=60),
                'gfvsx': st.column_config.NumberColumn(label='GF-xGF', width=60),
                'ga': st.column_config.NumberColumn(label='GA', width=60),
                'xga': st.column_config.NumberColumn(label='xGA', width=60),
                'gavsx': st.column_config.NumberColumn(label='GA-xGA', width=60),
                'diff': st.column_config.NumberColumn(label='GD', width=60),
                'xdiff': st.column_config.NumberColumn(label='xGD', width=60),
                'diffvsx': st.column_config.NumberColumn(label='GD-xGD', width=60),
            }
            st.markdown('<h6>Actual Goals vs Expected Goals</h6>', unsafe_allow_html=True)
            components.dataframe(self._df_team_gf_ga, column_config=column_config)
            st.text('GF: Goals For\txGF: Expected Goals For\tGA: Goals Against\txGA: Expected Goals Against\nGD: Goal Difference\txGF: Expected Goal Difference')

        with right_col:
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=200),
                'gp': st.column_config.NumberColumn(label='Games', width=70),
                'w': st.column_config.NumberColumn(label='Wins', width=70),
                'l': st.column_config.NumberColumn(label='Losses', width=70),
                'xgf': st.column_config.NumberColumn(label='Goals For', width=70),
                'xga': st.column_config.NumberColumn(label='Goals Against', width=70),
                'diff': st.column_config.NumberColumn(label='Goal Diff', width=70),
            }
            st.markdown('<h6>Expected Standings</h6>', unsafe_allow_html=True)
            components.dataframe(self._df_xg_standing, column_config=column_config)
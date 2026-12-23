import streamlit as st

from .page import Page
from .. import components


"""
Page that displays power play and penalty killing statistics
"""
class SpecialTeams(Page):
    def get_title(self) -> str:
        return 'Special Teams'


    def get_data(self) -> None:
        time_formatter = lambda x: f'{int(x) // 60:02d}:{int(x) % 60:02d}'

        self._df_special_teams_stats = self._display_data_repo.get_power_play_data()
        self._df_special_teams_stats['pp_time_for_formatted'] = self._df_special_teams_stats['pp_time_for'].apply(time_formatter)
        self._df_special_teams_stats['pp_time_against_formatted'] = self._df_special_teams_stats['pp_time_against'].apply(time_formatter)
        self._df_special_teams_stats['time_per_xg_for_formatted'] = self._df_special_teams_stats['time_per_xg_for'].apply(time_formatter)
        self._df_special_teams_stats['time_per_xg_against_formatted'] = self._df_special_teams_stats['time_per_xg_against'].apply(time_formatter)
        self._df_special_teams_stats['xdiff_per_60_min'] = \
            self._df_special_teams_stats['xg_for_per_60_min'] - self._df_special_teams_stats['xg_against_per_60_min'] 

        self._df_gf_vs_ga = self._df_special_teams_stats.sort_values(by='xdiff_per_60_min')[
            ['name', 'xg_for_per_60_min', 'xg_against_per_60_min']
        ]

        self._df_pp_stats = self._df_special_teams_stats.sort_values(by='time_per_xg_for')[
            ['name', 'pp_xg_for', 'pp_time_for_formatted', 'time_per_xg_for_formatted']
        ]
        self._df_pk_stats = self._df_special_teams_stats.sort_values(by='time_per_xg_against', ascending=False)[
            ['name', 'pp_xg_against', 'pp_time_against_formatted', 'time_per_xg_against_formatted']
        ]


    def get_components(self) -> None:
        self._special_team_scatter_plot = components.team_scatterplot(
            self._df_special_teams_stats['time_per_xg_for'], 
            self._df_special_teams_stats['time_per_xg_against'], 
            self._df_special_teams_stats['short_name'],
            x_label='Power Play Time per xG For',
            y_label='Shorthanded Time per xG Against',
        )
        self._special_team_scatter_plot.axes[0].invert_xaxis()
        self._special_team_scatter_plot.axes[0].xaxis.set_major_formatter(lambda x, _: f'{int(x) // 60:02d}:{int(x) % 60:02d}')
        self._special_team_scatter_plot.axes[0].yaxis.set_major_formatter(lambda x, _: f'{int(x) // 60:02d}:{int(x) % 60:02d}')

        self._goal_diff_plot = components.connected_dot_plot(
            self._df_gf_vs_ga['name'], 
            self._df_gf_vs_ga['xg_for_per_60_min'], 
            self._df_gf_vs_ga['xg_against_per_60_min'],
            'PPxG For',
            'PPxG Against'
        )

    
    def render_layout(self) -> None:
        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            st.markdown('<h5 style="text-align: center;">Power Play Time per xG For vs Shorthanded Time per xG Against</h5>', unsafe_allow_html=True)
            st.pyplot(self._special_team_scatter_plot, width='stretch')

        with right_col:
            st.markdown('<h5 style="text-align: center;">PP Expected Goals For per 60 Minutes vs PP Expected Goals Against per 60 Minutes</h5>', unsafe_allow_html=True)
            st.pyplot(self._goal_diff_plot)


        left_col, left_pad, right_col, right_pad = st.columns([3, 1, 3, 1], gap='large')

        with left_col:
            st.markdown('<h6>Power Play Expected Goals For</h6>', unsafe_allow_html=True)
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=200),
                'pp_xg_for': st.column_config.NumberColumn(label='PP xG For', width=100),
                'pp_time_for_formatted': st.column_config.TextColumn(label='Total PP Time', width=100),
                'time_per_xg_for_formatted': st.column_config.TextColumn(label='PP Time per xG', width=100),
            }
            components.dataframe(self._df_pp_stats, column_config=column_config)


        with right_col:
            st.markdown('<h6>Power Play Expected Goals Against</h6>', unsafe_allow_html=True)
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=200),
                'pp_xg_against': st.column_config.NumberColumn(label='PP xG Against', width=100),
                'pp_time_against_formatted': st.column_config.TextColumn(label='Total PK Time', width=100),
                'time_per_xg_against_formatted': st.column_config.TextColumn(label='PK Time per xG', width=100),
            }
            components.dataframe(self._df_pk_stats, column_config=column_config)
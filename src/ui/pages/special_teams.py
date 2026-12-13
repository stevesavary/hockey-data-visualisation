import streamlit as st

from .page import Page
from .. import components


"""
Page that displays power play and penalty killing statistics
"""
class SpecialTeams(Page):
    def get_title(self) -> str:
        return 'Special Teams'


    def render(self) -> None:
        self.get_data()
        self.get_components()
        self.render_layout()


    def get_data(self) -> None:
        time_formatter = lambda x: f'{int(x) // 60:02d}:{int(x) % 60:02d}'

        df_special_teams_stats = self._display_data.get_power_play_data()
        df_special_teams_stats['pp_time_for_formatted'] = df_special_teams_stats['pp_time_for'].apply(time_formatter)
        df_special_teams_stats['pp_time_against_formatted'] = df_special_teams_stats['pp_time_against'].apply(time_formatter)
        df_special_teams_stats['time_per_xg_for_formatted'] = df_special_teams_stats['time_per_xg_for'].apply(time_formatter)
        df_special_teams_stats['time_per_xg_against_formatted'] = df_special_teams_stats['time_per_xg_against'].apply(time_formatter)

        self.df_pp_stats = df_special_teams_stats.sort_values(by='time_per_xg_for')[
            ['name', 'pp_xg_for', 'pp_time_for_formatted', 'time_per_xg_for_formatted']
        ]
        self.df_pk_stats = df_special_teams_stats.sort_values(by='time_per_xg_against', ascending=False)[
            ['name', 'pp_xg_against', 'pp_time_against_formatted', 'time_per_xg_against_formatted']
        ]


    def get_components(self) -> None:
        pass

    
    def render_layout(self) -> None:
        left_col, left_pad, right_col, right_pad = st.columns([3, 1, 3, 1], gap='large')

        with left_col:
            st.markdown('<h6>Power Play Expected Goals For</h6>', unsafe_allow_html=True)
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=200),
                'pp_xg_for': st.column_config.NumberColumn(label='PP xG For', width=100),
                'pp_time_for_formatted': st.column_config.TextColumn(label='Total PP Time', width=100),
                'time_per_xg_for_formatted': st.column_config.TextColumn(label='PP Time per xG', width=100),
            }
            components.dataframe(self.df_pp_stats, column_config=column_config)


        with right_col:
            st.markdown('<h6>Power Play Expected Goals Against</h6>', unsafe_allow_html=True)
            column_config={
                'name': st.column_config.TextColumn(label='Team', width=200),
                'pp_xg_against': st.column_config.NumberColumn(label='PP xG Against', width=100),
                'pp_time_against_formatted': st.column_config.TextColumn(label='Total PK Time', width=100),
                'time_per_xg_against_formatted': st.column_config.TextColumn(label='PK Time per xG', width=100),
            }
            components.dataframe(self.df_pk_stats, column_config=column_config)
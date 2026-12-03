from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
import streamlit as st

from . import components

if TYPE_CHECKING:
    from display_queries import DisplayData


class Page(ABC):
    def __init__(self, display_data: DisplayData):
        self._display_data = display_data

    @abstractmethod
    def render(self):
        pass


class TeamPage(Page):
    def render(self):
        df_team_data = self._display_data.get_team_data()

        st.write('Expected Goals For vs Against')
        df_plot_data = df_team_data[['xgf', 'xga', 'short_name']]
        df_plot_data.rename(columns={'xgf': 'x', 'xga': 'y', 'short_name': 'img'}, inplace=True)
        components.scatterplot(df_plot_data.to_dict(orient='records'), x_label='Expected Goals For', y_label='Expected Goals Against')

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
            st.write('Teams Statistics')
            components.dataframe(df_team_data.drop(columns=['short_name']), column_config=column_config)
            st.text('GF - Goals For\txGF - Expected Goals For\tGA - Goals Against\txGA - Expected Goals Against\nGD - Goal Difference\txGF - Expected Goal Difference')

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
            st.write('Expected Standings')
            components.dataframe(self._display_data.get_xg_standing(), column_config=column_config)


class PlayerPage(Page):
    def render(self):
        df = self._display_data.get_player_data()
        components.player_stats(df)
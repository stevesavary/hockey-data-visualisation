from typing import TYPE_CHECKING

from .render import render_header, render_team_stats, render_player_stats

if TYPE_CHECKING:
    from display_queries import DisplayData


class UI:
    def __init__(self, display_data: DisplayData) -> None:
        self._display_data = display_data


    def show(self):
        df_team = self._display_data.get_team_data()
        df_player = self._display_data.get_player_data()

        render_header()
        render_team_stats(df_team)
        render_player_stats(df_player)
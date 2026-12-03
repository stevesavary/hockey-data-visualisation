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
        df = self._display_data.get_team_data()
        components.team_stats(df)


class PlayerPage(Page):
    def render(self):
        df = self._display_data.get_player_data()
        components.player_stats(df)
from __future__ import annotations
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
from matplotlib import pyplot as plt
from matplotlib.figure import Figure
import streamlit as st

if TYPE_CHECKING:
    from display_data_repo import DisplayDataRepo


"""
Base class of the different pages.
"""
class Page(ABC):
    def __init__(self, display_data_repo: DisplayDataRepo) -> None:
        self._display_data_repo = display_data_repo

    @abstractmethod
    def get_title(self) -> str:
        ...

    def render(self) -> None:
        self.get_data()
        self.render_filters()
        self.apply_filters()
        self.get_components()
        self.render_layout()

    def render_filters(self) -> None:
        pass

    def apply_filters(self) -> None:
        pass

    @abstractmethod
    def get_data(self) -> None:
        ...

    @abstractmethod
    def get_components(self) -> None:
        ...

    @abstractmethod
    def render_layout(self) -> None:
        ...

    def display_plot(self, fig: Figure) -> None:
        st.pyplot(fig)
        plt.close(fig)
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

if TYPE_CHECKING:
    from display_queries import DisplayData


"""
Root class of the different pages.
"""
class Page(ABC):
    def __init__(self, display_data: DisplayData) -> None:
        self._display_data = display_data

    @abstractmethod
    def get_title(self) -> str:
        pass

    def render(self) -> None:
        self.get_data()
        self.get_components()
        self.render_layout()

    @abstractmethod
    def get_data(self) -> None:
        pass

    @abstractmethod
    def get_components(self) -> None:
        pass

    @abstractmethod
    def render_layout(self) -> None:
        pass
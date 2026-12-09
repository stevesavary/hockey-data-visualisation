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

    @abstractmethod
    def render(self) -> None:
        pass
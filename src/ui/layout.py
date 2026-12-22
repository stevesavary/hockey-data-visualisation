from typing import TYPE_CHECKING
import streamlit as st

from config import AVAILABLE_SEASONS
from . import pages

if TYPE_CHECKING:
    from display_data_repo import DisplayDataRepo


"""
Main class of the UI. It displays the main layout and handles page selection
"""
class UI:
    def __init__(self, display_data_repo: DisplayDataRepo) -> None:
        self._display_data_repo = display_data_repo


    def show(self) -> None:
        print('Rendering UI')
        
        layout = Layout()

        selected_page = layout.render_sidebar()

        # Do not use a dictionary to match page names to class as it would instantiate every page every time the code is executed
        match selected_page:
            case 'Shots Analysis':
                page = pages.ShotsAnalysis(self._display_data_repo)
            case 'Team Stats':
                page = pages.TeamStats(self._display_data_repo)
            case 'Special Teams':
                page = pages.SpecialTeams(self._display_data_repo)
            case 'Player Stats':
                page = pages.PlayerStats(self._display_data_repo)
            case _:
                raise ValueError(f'Unknown page: {selected_page}')

        layout.render_header(page.get_title())
        page.render()


"""
Class that contains the main layout of the app
"""
class Layout:
    def render_header(self, title: str) -> None:
        st.markdown(
            f'<h3>{title}</h3>', 
            unsafe_allow_html=True
        )
        st.write('')


    def render_sidebar(self) -> str:
        st.sidebar.selectbox(
            label='Season',
            options=AVAILABLE_SEASONS,
            key='season'
        )

        return st.sidebar.radio(
                'Navigation',
                ['Shots Analysis', 'Team Stats', 'Special Teams', 'Player Stats']
            )
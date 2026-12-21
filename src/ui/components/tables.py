from __future__ import annotations
from typing import TYPE_CHECKING
import streamlit as st

if TYPE_CHECKING:
    import pandas as pd

from .filters import dropdown_filter


def dataframe(df: pd.DataFrame, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }
    # Add 10 pixels to the calculated width as the cells themselves can add width
    width = sum(col['width'] for col in column_config.values())+10 if column_config is not None else 1100

    st.dataframe(
        df.style.format(format_dict),  # type: ignore
        height='content',
        hide_index=True,
        column_config=column_config,
        width=width
    )    


def player_dataframe(df: pd.DataFrame, fields: list[str], key:str, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }
    df = df[fields].copy()
    width = sum(col['width'] for col in column_config.values())+10 if column_config is not None else 600

    if 'position' in fields:
        position_filter_options = {
            'Forwards': 'F',
            'Defensemen': 'D',
            'Goaltenders': 'G',
        }
        position_filter = dropdown_filter(position_filter_options, 'All Positions', 150, key)

        if position_filter is not None:
            df = df[df['position'] == position_filter]    

    st.dataframe(
        df.style.format(format_dict),  # type: ignore
        height=600,
        width=width,
        hide_index=True,
        column_config=column_config
    ) 
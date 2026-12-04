import streamlit as st
import pandas as pd
import math
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg


def team_dataframe(df: pd.DataFrame, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }

    st.dataframe(
        df.style.format(format_dict),  # type: ignore
        height='content',
        hide_index=True,
        column_config=column_config
    )    


def player_dataframe(df: pd.DataFrame, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }

    situation_fields = {
        'Total': ['g', 'xg', 'diff'],
        'Even Strength': ['esg', 'esxg', 'esdiff'],
        'Power Play': ['ppg', 'ppxg', 'ppdiff'],
        'Short Handed': ['shg', 'shxg', 'shdiff']
    }
    situation = st.segmented_control(
        'Situation Selection',
        options=list(situation_fields.keys()),
        default='Total',
        label_visibility='collapsed'
    )
    df = df[['name', 'position'] + situation_fields[situation]].rename( # type: ignore
        columns=dict(zip(situation_fields[situation], situation_fields['Total'])) # type: ignore
    ) 

    position_filter_options = {
        'A': 'All',
        'F': 'Forwards',
        'D': 'Defensemen',
        'G': 'Goaltenders',
    }
    position_filter = st.selectbox(
        'Position Filter', 
        options=list(position_filter_options.keys()),
        format_func=lambda key: position_filter_options[key],
        width=150
    )
    if position_filter != 'A':
        df = df[df['position'] == position_filter]    

    st.dataframe(
        df.style.format(format_dict),  # type: ignore
        height=600,
        width=600,
        hide_index=True,
        column_config=column_config
    )         


def team_scatterplot(plot_data: list[dict], x_label: str='', y_label: str='') -> None:
    max_x = max(d['x'] for d in plot_data)
    min_x = min(d['x'] for d in plot_data)
    max_y = max(d['y'] for d in plot_data)
    min_y = min(d['y'] for d in plot_data)
    
    fig, ax = plt.subplots(figsize=(6, 4))

    for point in plot_data:
        img = mpimg.imread(f'img/{point["img"]}.png')
        image_box = OffsetImage(img, zoom=0.4)

        annotation = AnnotationBbox(
            image_box,
            (point['x'], point['y']),
            frameon=False
        )
        ax.add_artist(annotation)

    ax.set_facecolor('#F1DDC6')
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlim(math.floor(min_x*4)/4, math.ceil(max_x*4)/4)
    ax.set_ylim(math.ceil(max_y*4)/4, math.floor(min_y*4)/4)
    ax.set_xlabel(x_label, fontsize=8)
    ax.set_ylabel(y_label, fontsize=8)
    ax.tick_params(labelsize=8)

    st.pyplot(fig, width='content') 
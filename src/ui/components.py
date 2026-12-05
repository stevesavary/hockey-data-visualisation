from matplotlib.ticker import MaxNLocator
import streamlit as st
import pandas as pd
import numpy as np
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


def player_dataframe(df: pd.DataFrame, key:str, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }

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
        width=150,
        key=f'sb_sit_{key}'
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


def player_scatterplot(x: pd.Series, y: pd.Series, labels: pd.Series, x_label: str='', y_label: str='') -> None:
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.scatter(x, y, color="blue", alpha=0.6, marker='.')

    # Add label to points that are either
    # - Top 5 in actual goals
    # - Top 5 in expected goals
    # - Among the 20 players the furthest away from the G=xG line
    points_to_label = set()
    deviation = np.abs(np.array(y) - np.array(x))
    points_to_label.update(np.argsort(deviation)[-20:])
    points_to_label.update(np.argsort(x)[-5:])
    points_to_label.update(np.argsort(y)[-5:])

    for index in points_to_label:
        ax.annotate(
            labels[index], 
            (x[index], y[index]), 
            fontsize=4, xytext=(0, 2), 
            textcoords='offset points', rotation=45
        )

    ax.plot([0, max(x)], [0, max(x)],
         linestyle='--', linewidth=1, alpha=0.7)
        
    ax.set_facecolor('#F1DDC6')
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    st.pyplot(fig)
import streamlit as st
import pandas as pd
import numpy as np
from dataclasses import dataclass
import math
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator


@dataclass
class PlotBounds:
    left: float
    right: float
    bottom: float
    top: float


def situation_filter(key: str) -> str:
    situation_filters = {
        'Total': '',
        'Even Strength': 'EQ',
        'Power Play': 'PP',
        'Shorthanded': 'PK'
    }
    selected_situation = st.segmented_control(
        'Situation Selection',
        options=list(situation_filters.keys()),
        default='Total',
        required=True,
        label_visibility='collapsed',
        key=f'sb_sit_{key}'
    )
    return situation_filters[selected_situation]


def dropdown_filter(options: dict, all_label: str | None, width: int, key: str) -> str | None:
    if all_label is not None:
        options = {
            all_label: None,
            **options
        }
    filter_value = st.selectbox(
        label='Filter',
        options=list(options.keys()),
        width=width,
        label_visibility='collapsed',
        key=f'sb_sit_{key}'
    )
    return options[filter_value]


def dataframe(df: pd.DataFrame, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }

    st.dataframe(
        df.style.format(format_dict),  # type: ignore
        height='content',
        hide_index=True,
        column_config=column_config, width=1100
    )    


def player_dataframe(df: pd.DataFrame, key:str, column_config: dict | None=None) -> None:
    format_dict = {
        col: '{:,.2f}'
        for col in df.select_dtypes(include='float').columns
    }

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
        img = plt.imread(f'img/{point["img"]}.png')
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


def shot_scatterplot(x: pd.Series, y: pd.Series, colors: pd.Series, x_label: str='', y_label: str='') -> None:
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.scatter(x, y, color=colors, alpha=0.6, marker='.')

    ax.set_facecolor('#F1DDC6')
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    st.pyplot(fig)


def heat_map(x: pd.Series, y: pd.Series, weights: pd.Series, plot_bound: PlotBounds, show_average: bool=False) -> None:
    x_size = (plot_bound.right - plot_bound.left) / 5
    y_size = (plot_bound.top - plot_bound.bottom) / 5
    fig, ax = plt.subplots(figsize=(x_size, y_size))

    colors = [
        (1, 1, 1, 0),  # Transparent
        (0, 0.65, 0.2, 1),  # Green
        (1, 1, 0, 1),  # Yellow
        (1, 0.5, 0, 1),  # Orange
        (1, 0.5, 0, 1),  # Orange
        (1, 0, 0, 1),   # Red
        (1, 0, 0, 1),   # Red
    ]
    cmap = LinearSegmentedColormap.from_list(
        'transparent_green_yellow_red',
        colors,
        N=256
    )
    background = plt.imread(f'img/rink.png')

    density, x_edges, y_edges = np.histogram2d(
        x, y,
        bins=48,
        range=[
            [plot_bound.left, plot_bound.right], 
            [plot_bound.bottom, plot_bound.top]
        ],
        weights=weights
    )
    if show_average:
        count, _, _ = np.histogram2d(
            x, y,
            bins=[x_edges, y_edges]
        )
        density = np.divide(
            density,
            count,
            out=np.zeros_like(density),
            where=count > 0
        )

    ax.imshow(
        background,
        origin='upper',
        extent=(
            plot_bound.left, plot_bound.right, 
            plot_bound.bottom, plot_bound.top,
        ),
        aspect='auto'
    )
    ax.imshow(
        density.T,
        origin='lower',
        extent=(
            plot_bound.left, plot_bound.right, 
            plot_bound.bottom, plot_bound.top,
        ),
        cmap=cmap,
        interpolation='bicubic',
        alpha=0.8,
        aspect='auto'
    )
    ax.set_xticks([])
    ax.set_yticks([])
   
    st.pyplot(fig)


def histogram(data: list[pd.DataFrame], bins: list[float], labels: list[str], x_label: str='', y_label: str='') -> None:
    fig, ax = plt.subplots(figsize=(6, 4))
    
    ax.hist(
        data,
        bins=bins,
        stacked=True,
        label=labels
    )
    ax.set_facecolor('#F1DDC6')
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.legend()

    st.pyplot(fig)


def bar_chart(categ: pd.Series, values: pd.Series) -> None:
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.bar(categ, values)

    st.pyplot(fig)
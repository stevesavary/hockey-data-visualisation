from __future__ import annotations
from typing import TYPE_CHECKING
from matplotlib.figure import Figure
import numpy as np
from dataclasses import dataclass
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MaxNLocator

if TYPE_CHECKING:
    import pandas as pd


BACKGROUND_COLOR = '#F1DDC6'
BLUE = '#3498DB'
ORANGE = '#F57B08'
RED = '#E74C3C'
GREEN = '#2ECC71'
    

@dataclass
class PlotBounds:
    left: float
    right: float
    bottom: float
    top: float


def team_scatterplot(x: pd.Series, y: pd.Series, img: pd.Series, x_label: str='', y_label: str='') -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)

    for x_coord, y_coord, image in zip(x, y, img):
        image_box = OffsetImage(plt.imread(f'img/{image}.png'), zoom=0.5)

        annotation = AnnotationBbox(
            image_box,
            (x_coord, y_coord),
            frameon=False
        )
        ax.add_artist(annotation)

    ax.set_facecolor(BACKGROUND_COLOR)
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlim(x.min() * 0.98, x.max() * 1.02)
    ax.set_ylim(y.min() * 0.98, y.max() * 1.02)
    ax.set_xlabel(x_label, fontsize=8)
    ax.set_ylabel(y_label, fontsize=8)
    ax.tick_params(labelsize=8)

    ax.axvline(x.mean(), linestyle='--', linewidth=1, alpha=0.7)
    ax.axhline(y.mean(), linestyle='--', linewidth=1, alpha=0.7)
    ax.text(1, y.mean(), 'League Average', transform=ax.get_yaxis_transform(), ha='right', va='bottom', fontsize=5, alpha=0.7)

    fig.tight_layout()
    return fig


def player_scatterplot(x: pd.Series, y: pd.Series, labels: pd.Series, show_x_y_line: bool, x_label: str='', y_label: str='') -> Figure:
    # Drop the dataframe index since the labelling requires a positional index
    x = x.reset_index(drop=True)
    y = y.reset_index(drop=True)
    labels = labels.reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(6, 4))

    ax.scatter(x, y, color="blue", alpha=0.6, marker='.')

    # Add label to points that are either
    # - Top 8 in x
    # - Top 8 in y
    # - Among the 15 players the furthest away from the x=y line, corrected to account for their ranges
    # - Among the top 10 players in x*y, corrected to account for their range (to show the top right corner data points)
    x_range = np.ptp(x)
    y_range = np.ptp(y)
    if x_range != 0 and y_range != 0:
        range_ratio = y_range / x_range
        points_to_label = set()
        deviation = np.abs(np.array(y) - np.array(x)*range_ratio)
        points_to_label.update(np.argsort(deviation)[-15:])
        points_to_label.update(np.argsort(x)[-8:])
        points_to_label.update(np.argsort(y)[-8:])
        points_to_label.update(np.argsort((x/x_range)*(y/y_range))[-10:])

        for index in points_to_label:
            ax.annotate(
                labels[index], 
                (x[index], y[index]), 
                fontsize=4, xytext=(0, 2), 
                textcoords='offset points', rotation=45
            )

    if show_x_y_line:
        ax.plot([0, max(x)], [0, max(x)], linestyle='--', linewidth=1, alpha=0.7)
        
    ax.set_facecolor(BACKGROUND_COLOR)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    return fig


def shot_scatterplot(x: pd.Series, y: pd.Series, colors: pd.Series, x_label: str='', y_label: str='') -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.scatter(x, y, color=colors, alpha=0.6, marker='.')

    ax.set_facecolor(BACKGROUND_COLOR)
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    fig.tight_layout()
    return fig


def heat_map(x: pd.Series, y: pd.Series, weights: pd.Series, plot_bound: PlotBounds, show_average: bool) -> Figure:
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

    fig.tight_layout()
    return fig


def histogram(data: list[pd.Series], bins: list[float], labels: list[str], x_label: str='', y_label: str='') -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4))
    
    ax.hist(
        data,
        bins=bins,
        stacked=True,
        label=labels
    )
    ax.set_facecolor(BACKGROUND_COLOR)
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.legend()

    fig.tight_layout()
    return fig


def bar_chart(categ: pd.Series, values: pd.Series) -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4))

    ax.bar(categ, values)
    ax.set_facecolor(BACKGROUND_COLOR)
    ax.tick_params(axis='x', labelsize=5)

    fig.tight_layout()
    return fig


def horizontal_bar_chart(categ: pd.Series, values: pd.Series) -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4))

    colors = [GREEN if v > 0 else RED for v in values]

    bars = ax.barh(categ, values, color=colors)
    ax.set_facecolor(BACKGROUND_COLOR)
    ax.grid(axis='x', linestyle='--', linewidth=0.5, alpha=0.7)

    for bar in bars:
        y = bar.get_y() + bar.get_height() / 2
        width = bar.get_width()
        if width > 0:
            ax.text(-1, y, f'{width:.1f}',va='center', ha='right') 
        else:
             ax.text(1, y, f'{width:.1f}',va='center', ha='left')         

    fig.tight_layout()
    return fig


def connected_dot_plot(categ: pd.Series, data_1: pd.Series, data_2: pd.Series, data_1_legend: str, data_2_legend: str) -> Figure:
    fig, ax = plt.subplots(figsize=(6, 4))

    for name, value_1, value_2 in zip(categ, data_1, data_2):
        color = (GREEN if value_1 > value_2 else RED)

        # Connecting line
        ax.plot(
            [value_1, value_2],
            [name, name],
            color=color,
            linewidth=2,
            zorder=1
        )
        # Markers
        ax.scatter(
            value_1, name,
            color=BLUE,
            s=65,
            zorder=2
        )
        ax.scatter(
            value_2, name,
            color=ORANGE,
            s=65,
            zorder=2
        )

    ax.set_facecolor(BACKGROUND_COLOR)
    ax.grid(axis='x', linestyle='--', linewidth=0.5, alpha=0.7)
    ax.legend(
        handles=[
            Line2D([], [], marker='o', color='w',
                    markerfacecolor=BLUE, label=data_1_legend),
            Line2D([], [], marker='o', color='w',
                    markerfacecolor=ORANGE, label=data_2_legend)
        ],
        loc='lower right'
    )

    fig.tight_layout()
    return fig
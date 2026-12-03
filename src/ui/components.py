import streamlit as st
import pandas as pd
import math
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg


def dataframe(df: pd.DataFrame, column_config: dict | None=None):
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


def scatterplot(plot_data: list[dict], x_label: str='', y_label: str=''):
    max_x = max(d['x'] for d in plot_data)
    min_x = min(d['x'] for d in plot_data)
    max_y = max(d['y'] for d in plot_data)
    min_y = min(d['y'] for d in plot_data)
    
    fig, ax = plt.subplots(figsize=(6, 4))

    for point in plot_data:
        img = mpimg.imread(f'img/{point["img"]}.png')
        image_box = OffsetImage(img, zoom=0.3)

        annotation = AnnotationBbox(
            image_box,
            (point['x'], point['y']),
            frameon=False
        )
        ax.add_artist(annotation)

    ax.set_facecolor('#F1DDC6')
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.7)
    ax.set_xlim(math.floor(min_x*0.95), math.ceil(max_x*1.05))
    ax.set_ylim(math.ceil(max_y*1.05), math.floor(min_y*0.95))
    ax.set_xlabel(x_label, fontsize=8)
    ax.set_ylabel(y_label, fontsize=8)
    ax.tick_params(labelsize=8)

    st.pyplot(fig, width='content')


def player_stats(df_player_stats: pd.DataFrame):
    st.write('Players xG Stats')
    st.dataframe(
        df_player_stats.sort_values(
            by="gvsxg",
            ascending=False
        ),
        hide_index=True
    )   
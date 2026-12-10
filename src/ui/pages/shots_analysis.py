import streamlit as st
import pandas as pd
import numpy as np

from .page import Page
from .. import components


"""
Page that displays shot analysis
"""
class ShotsAnalysis(Page):
    def get_title(self) -> str:
        return 'Shots Analysis (Non Empty Net Shots Only)'

    
    def render(self) -> None:
        df_shot = self._display_data.get_shot_data()

        # Shot heat maps
        plot_bound = components.PlotBounds(
            left=0, right=30, bottom=0, top=24
        )
        df_shot_off_zone = df_shot[df_shot['posY'] <= plot_bound.top]

        situation_filters = {
            'Total': '',
            'Even Strength': 'EQ',
            'Power Play': 'PP',
            'Short Handed': 'PK'
        }
        selected_situation = st.segmented_control(
            'Situation Selection',
            options=list(situation_filters.keys()),
            default='Total',
            required=True,
            label_visibility='collapsed'
        )
        situation_filter = situation_filters[selected_situation]

        if situation_filter != '':
            df_shot_off_zone = df_shot_off_zone[df_shot_off_zone['sit'] == situation_filter]

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            st.markdown('<h5 style="text-align: center;">Shots Heat Map</h5>', unsafe_allow_html=True)
            components.heat_map(
                x=df_shot_off_zone['posX'], 
                y=df_shot_off_zone['posY'], 
                weights=pd.Series(1, index=df_shot_off_zone.index),
                plot_bound=plot_bound,
                show_average=False
            )

        with right_col:
            st.markdown('<h5 style="text-align: center;">Expected Goals per Shot Heat Map</h5>', unsafe_allow_html=True)
            components.heat_map(
                x=df_shot_off_zone['posX'], 
                y=df_shot_off_zone['posY'], 
                weights=df_shot_off_zone['xg'],
                plot_bound=plot_bound,
                show_average=True
            )

        st.write('')
        # xG distribution histogram
        left_col, right_col = st.columns([1,1], gap='large')

        with left_col:
            st.markdown('<h5 style="text-align: center;">xG Distribution</h5>', unsafe_allow_html=True)

            bins = np.arange(0, 0.5, 0.025).tolist()
            df_non_goals = df_shot.loc[df_shot['type'] != 'GOAL', 'xg']
            df_goals = df_shot.loc[df_shot['type'] == 'GOAL', 'xg']
            hist_data = [df_non_goals, df_goals]
            components.histogram(hist_data, bins, ['Non Goals', 'Goals'])

        # Shot breakdown table
        left_col, right_col = st.columns([2, 1])

        with left_col:
            df_shot_breakdown = self._display_data.get_shot_breakdown()
            column_config={
                'shotType': st.column_config.TextColumn(label='Breakdown', width=150),
                'shots': st.column_config.NumberColumn(label='Shots', width=100),
                'miss': st.column_config.NumberColumn(label='Missed the Net', width=100),
                'saves': st.column_config.NumberColumn(label='Saved', width=100),
                'posts': st.column_config.NumberColumn(label='Hit the Posts', width=100),
                'goals': st.column_config.NumberColumn(label='Goals Scored', width=100),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'shooting_pct': st.column_config.NumberColumn(label='Shooting %', width=100),
                'xg_per_100_shot': st.column_config.NumberColumn(label='xG / 100 Shots', width=100),
                'goals_above_xg': st.column_config.NumberColumn(label='G above xG', width=100),
            }
            st.markdown('<h5>Shots Breakdown</h5>', unsafe_allow_html=True)
            components.dataframe(df_shot_breakdown, column_config=column_config)
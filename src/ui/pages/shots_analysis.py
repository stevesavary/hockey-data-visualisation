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
        df_shot_breakdown = self._display_data.get_shot_breakdown()

        left_filter, right_filter = st.columns([1,7])

        with left_filter:
            # Team filter
            df_team = self._display_data.get_team_data()
            team_dict = df_team.set_index('name')['team_id'].to_dict()
            team_filter = components.dropdown_filter(team_dict, 'All Teams', 150, 'team_filter')

        with right_filter:
            # Situation filter
            situation_filter = components.situation_filter('heat_map')

        st.write('')

        # Apply filters
        if team_filter is not None:
            df_shot = df_shot[df_shot['team_id'] == team_filter]
            df_shot_breakdown = df_shot_breakdown[df_shot_breakdown['team_id'] == team_filter].drop('team_id', axis=1)
        else:
            df_shot_breakdown = df_shot_breakdown.groupby('shotType', as_index=False, sort=False).agg(
                shots=('shots', 'sum'),
                miss=('miss', 'sum'),
                saves=('saves', 'sum'),
                posts=('posts', 'sum'),
                goals=('goals', 'sum'),
                xg=('xg', 'sum'),
                goals_above_xg=('goals_above_xg', 'sum')
            )
            df_shot_breakdown['shooting_pct'] = 100 * df_shot_breakdown['goals'] / df_shot_breakdown['shots']
            df_shot_breakdown['xg_per_100_shot'] = 100 * df_shot_breakdown['xg'] / df_shot_breakdown['shots']

        if situation_filter != '':
            df_shot = df_shot[df_shot['sit'] == situation_filter]        

        # Shot heat maps
        plot_bound = components.PlotBounds(
            left=0, right=30, bottom=0, top=24
        )
        df_shot_off_zone = df_shot[df_shot['posY'] <= plot_bound.top]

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

        left_col, right_col = st.columns([1,1], gap='large')

        with left_col:
            # xG distribution histogram
            st.markdown('<h5 style="text-align: center;">Expected Goals Distribution</h5>', unsafe_allow_html=True)

            bins = np.arange(0, 0.5, 0.025).tolist()
            df_non_goals = df_shot.loc[df_shot['type'] != 'GOAL', 'xg']
            df_goals = df_shot.loc[df_shot['type'] == 'GOAL', 'xg']
            hist_data = [df_non_goals, df_goals]
            components.histogram(
                hist_data, 
                bins, 
                labels=['Non Goals', 'Goals'],
                x_label='Expected Goals',
                y_label='Shots'
            )

        with right_col:
            # Shot distance vs xG scatter plot
            st.markdown('<h5 style="text-align: center;">Distance vs Expected Goals</h5>', unsafe_allow_html=True)

            df_shot_off_zone['color'] = np.where(df_shot_off_zone['type']=='GOAL', 'red', 'blue')

            components.shot_scatterplot(
                x=df_shot_off_zone['distance'], 
                y=df_shot_off_zone['xg'],
                colors=df_shot_off_zone['color'],
                x_label='Shot Distance',
                y_label='Expected Goals'
            )

        left_col, right_col = st.columns([4, 4])

        with left_col:
            # Shot breakdown table
            column_config={
                'shotType': st.column_config.TextColumn(label='Breakdown', width=100),
                'shots': st.column_config.NumberColumn(label='Shots', width=60),
                'miss': st.column_config.NumberColumn(label='Missed', width=60),
                'saves': st.column_config.NumberColumn(label='Saved', width=60),
                'posts': st.column_config.NumberColumn(label='Posts', width=60),
                'goals': st.column_config.NumberColumn(label='Goals', width=60),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'shooting_pct': st.column_config.NumberColumn(label='Shooting %', width=100),
                'xg_per_100_shot': st.column_config.NumberColumn(label='xG / 100 Shots', width=100),
                'goals_above_xg': st.column_config.NumberColumn(label='G above xG', width=100),
            }
            st.markdown('<h5>Shots Breakdown</h5>', unsafe_allow_html=True)
            components.dataframe(df_shot_breakdown, column_config=column_config)

        with right_col:
            df_bar_chart = df_shot_breakdown[df_shot_breakdown['shotType'].isin(['Blue Line', 'Low Slot', 'High Slot'])]
            st.markdown('<h5 style="text-align: center;">Expected Goals per 100 Shots</h5>', unsafe_allow_html=True)
            components.bar_chart(df_bar_chart['shotType'], df_bar_chart['xg_per_100_shot'])
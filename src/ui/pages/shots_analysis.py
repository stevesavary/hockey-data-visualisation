from typing import TYPE_CHECKING
import streamlit as st
import pandas as pd
import numpy as np

from .page import Page
from .. import components

if TYPE_CHECKING:
    from display_data_repo import DisplayDataRepo


"""
Page that displays shot analysis
"""
class ShotsAnalysis(Page):
    PLOT_BOUND = components.PlotBounds(left=0, right=30, bottom=0, top=24)

    def get_title(self) -> str:
        return 'Shots Analysis'


    def render(self) -> None:
        self.get_data()
        self.render_filters()
        self.get_components()
        self.render_layout()


    def get_data(self) -> None:
        self.team_dict = self._display_data_repo.get_team_data().set_index('name')['team_id'].to_dict()

        self.df_shot = self._display_data_repo.get_shot_data()
        self.df_shot['scatterplot_color'] = np.where(self.df_shot['type']=='GOAL', 'red', 'blue')
        self.df_shot_off_zone = self.df_shot[self.df_shot['posY'] <= self.PLOT_BOUND.top]

        self.df_shot_breakdown = self._display_data_repo.get_shot_breakdown()
        self.df_bar_chart = self.df_shot_breakdown[self.df_shot_breakdown['location'].isin(
            ['Blue Line', 'Top of Circles', 'Left Wing', 'Right Wing', 'Left Circle', 'Right Circle', 'High Slot', 'Low Slot', 'Behind the Net']
        )]


    def get_components(self) -> None:
        self.shots_heat_map = components.heat_map(
            x=self.df_shot_off_zone['posX'], 
            y=self.df_shot_off_zone['posY'], 
            weights=pd.Series(1, index=self.df_shot_off_zone.index),
            plot_bound=self.PLOT_BOUND,
            show_average=False
        )
        self.xg_heat_map = components.heat_map(
            x=self.df_shot_off_zone['posX'], 
            y=self.df_shot_off_zone['posY'], 
            weights=self.df_shot_off_zone['xg'],
            plot_bound=self.PLOT_BOUND,
            show_average=True
        )
        df_non_goals = self.df_shot.loc[self.df_shot['type'] != 'GOAL', 'xg']
        df_goals = self.df_shot.loc[self.df_shot['type'] == 'GOAL', 'xg']
        self.xg_historgram = components.histogram(
            data=[df_non_goals, df_goals], 
            bins=np.arange(0, 0.5, 0.025).tolist(), 
            labels=['Non Goals', 'Goals'],
            x_label='Expected Goals',
            y_label='Shots'
        )
        self.distance_scatterplot = components.shot_scatterplot(
            x=self.df_shot_off_zone['distance'], 
            y=self.df_shot_off_zone['xg'],
            colors=self.df_shot_off_zone['scatterplot_color'],
            x_label='Distance to Net [m]',
            y_label='Expected Goals'
        )
        self.xg_bar_chart = components.bar_chart(
            self.df_bar_chart['location'], 
            self.df_bar_chart['xg_per_100_shot']
        )


    def apply_filter(self, team_filter: str | None, strength_filter: str | None) -> None:
        if strength_filter is not None:
            self.df_shot = self.df_shot[self.df_shot['sit'] == strength_filter]
            self.df_shot_off_zone = self.df_shot_off_zone[self.df_shot_off_zone['sit'] == strength_filter]  
            self.df_shot_breakdown = self.df_shot_breakdown[self.df_shot_breakdown['sit'] == strength_filter]
        else:
            self.df_shot_breakdown = self.df_shot_breakdown[self.df_shot_breakdown['sit'].isna()]

        if team_filter is not None:
            self.df_shot_off_zone = self.df_shot_off_zone[self.df_shot_off_zone['team_id'] == team_filter]
            self.df_shot = self.df_shot[self.df_shot['team_id'] == team_filter]
            self.df_shot_breakdown = self.df_shot_breakdown[
                self.df_shot_breakdown['team_id'] == team_filter
            ].drop(['team_id', 'sit'], axis=1)
        else:
            self.df_shot_breakdown = self.df_shot_breakdown.groupby('location', as_index=False, sort=False).agg(
                shots=('shots', 'sum'),
                miss=('miss', 'sum'),
                saves=('saves', 'sum'),
                posts=('posts', 'sum'),
                goals=('goals', 'sum'),
                xg=('xg', 'sum'),
                goals_above_xg=('goals_above_xg', 'sum')
            )
            self.df_shot_breakdown['shooting_pct'] = 100 * self.df_shot_breakdown['goals'] / self.df_shot_breakdown['shots']
            self.df_shot_breakdown['xg_per_100_shot'] = 100 * self.df_shot_breakdown['xg'] / self.df_shot_breakdown['shots']

        self.df_bar_chart = self.df_shot_breakdown[self.df_shot_breakdown['location'].isin(
            ['Blue Line', 'Top of Circles', 'Left Wing', 'Right Wing', 'Left Circle', 'Right Circle', 'High Slot', 'Low Slot', 'Behind the Net']
        )]


    def render_filters(self) -> None:
        left_filter, right_filter = st.columns([1,7])

        with left_filter:
            # Team filter
            team_filter = components.dropdown_filter(self.team_dict, 'All Teams', 150, 'team_filter')

        with right_filter:
            # Strength filter
            strength_filter = components.strength_filter('strength_filter')

        st.write('')
        self.apply_filter(team_filter, strength_filter)


    def render_layout(self) -> None:
        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            # Shots heat map
            st.markdown('<h5 style="text-align: center;">Shots Heat Map (Non Empty Net Shots Only)</h5>', unsafe_allow_html=True)
            st.pyplot(self.shots_heat_map)

        with right_col:
            # xG heat map
            st.markdown('<h5 style="text-align: center;">Expected Goals per Shot Heat Map (Non Empty Net Shots Only)</h5>', unsafe_allow_html=True)
            st.pyplot(self.xg_heat_map)

        st.write('')

        left_col, right_col = st.columns([1,1], gap='large')

        with left_col:
            # xG distribution histogram
            st.markdown('<h5 style="text-align: center;">Expected Goals Distribution</h5>', unsafe_allow_html=True)
            st.pyplot(self.xg_historgram)

        with right_col:
            # Shot distance vs xG scatter plot
            st.markdown('<h5 style="text-align: center;">Distance vs Expected Goals</h5>', unsafe_allow_html=True)
            st.pyplot(self.distance_scatterplot)

        left_col, right_col = st.columns([4, 4])

        with left_col:
            # Shot breakdown table
            column_config={
                'location': st.column_config.TextColumn(label='Location', width=120),
                'shots': st.column_config.NumberColumn(label='Shots', width=60),
                'miss': st.column_config.NumberColumn(label='Missed', width=60),
                'saves': st.column_config.NumberColumn(label='Saved', width=60),
                'posts': st.column_config.NumberColumn(label='Posts', width=60),
                'goals': st.column_config.NumberColumn(label='Goals', width=60),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=90),
                'shooting_pct': st.column_config.NumberColumn(label='Shooting %', width=90),
                'xg_per_100_shot': st.column_config.NumberColumn(label='xG / 100 Shots', width=90),
                'goals_above_xg': st.column_config.NumberColumn(label='G above xG', width=90),
            }
            st.markdown('<h5>Shots Breakdown</h5>', unsafe_allow_html=True)
            components.dataframe(self.df_shot_breakdown, column_config=column_config)

        with right_col:
            st.markdown('<h5 style="text-align: center;">Expected Goals per 100 Shots</h5>', unsafe_allow_html=True)
            st.pyplot(self.xg_bar_chart)
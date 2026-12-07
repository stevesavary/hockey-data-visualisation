from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
import streamlit as st
import pandas as pd

from . import components

if TYPE_CHECKING:
    from display_queries import DisplayData


class Page(ABC):
    def __init__(self, display_data: DisplayData) -> None:
        self._display_data = display_data

    @abstractmethod
    def render(self) -> None:
        pass


class ShotsAnalysis(Page):
    def render(self) -> None:
        plot_bound = components.PlotBounds(
            left=0, right=30, bottom=0, top=24
        )
        df_shot = self._display_data.get_shot_data()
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
        st.markdown('<h5 style="text-align: center;">Shots Breakdown</h5>', unsafe_allow_html=True)
        components.dataframe(df_shot_breakdown, column_config=column_config)
        

class TeamPage(Page):
    def render(self) -> None:
        df_team_stats = self._display_data.get_team_data()

        left_pad, main_col, right_pad = st.columns([1, 4, 1])

        with main_col:
            st.markdown('<h5 style="text-align: center;">Expected Goals For vs Against</h5>', unsafe_allow_html=True)
            df_plot_data = df_team_stats[['gp', 'xgf', 'xga', 'short_name']]
            df_plot_data['xgf'] = df_plot_data['xgf'] / df_plot_data['gp']
            df_plot_data['xga'] = df_plot_data['xga'] / df_plot_data['gp']
            df_plot_data.drop('gp', axis=1)
            df_plot_data.rename(columns={'xgf': 'x', 'xga': 'y', 'short_name': 'img'}, inplace=True)
            components.team_scatterplot(df_plot_data.to_dict(orient='records'), x_label='xG For per game', y_label='xG Against per game')

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
            column_config={
                'name': 'Team',
                'gp': 'Games',
                'gf': 'GF',
                'xgf': 'xGF',
                'gfvsx': 'GF-xGF',
                'ga': 'GA',
                'xga': 'xGA',
                'gavsx': 'GA-xGA',
                'diff': 'GD',
                'xdiff': 'xGD',
                'diffvsx': 'GD-xGD',
            }
            st.markdown('<h6>Teams Statistics</h6>', unsafe_allow_html=True)
            components.dataframe(df_team_stats.drop(columns=['short_name']), column_config=column_config)
            st.text('GF: Goals For\txGF: Expected Goals For\tGA: Goals Against\txGA: Expected Goals Against\nGD: Goal Difference\txGF: Expected Goal Difference')

        with right_col:
            column_config={
                'name': 'Team',
                'gp': 'Games',
                'w': 'Wins',
                'l': 'Losss',
                'xgf': 'Goals For',
                'xga': 'Goals Against',
                'diff': 'Goal Diff',
            }
            st.markdown('<h6>Expected Standings</h6>', unsafe_allow_html=True)
            components.dataframe(self._display_data.get_xg_standing(), column_config=column_config)


class PlayerPage(Page):
    def render(self) -> None:
        df_player_xg = self._display_data.get_player_data()

        left_pad, main_col, right_pad = st.columns([1, 4, 1])

        with main_col:
            st.markdown('<h5 style="text-align: center;">Actual Goals vs Expected Goals for Every Player</h5>', unsafe_allow_html=True)
            components.player_scatterplot(
                df_player_xg['xg'], 
                df_player_xg['g'], 
                df_player_xg['name'],
                x_label='Expected Goals', 
                y_label='Actual Goals'
            )

        left_col, right_col = st.columns([1, 1], gap='large')

        with left_col:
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
                required=True,
                label_visibility='collapsed'
            )
            df_display = df_player_xg[['name', 'position'] + situation_fields[situation]]
            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=100),
                situation_fields[situation][0]: st.column_config.NumberColumn(label='Actual Goals', width=100),
                situation_fields[situation][1]: st.column_config.NumberColumn(label='Expected Goals', width=100),
                situation_fields[situation][2]: st.column_config.NumberColumn(label='G-xG', width=100),
            }
            components.player_dataframe(df_display, 'xgtot', column_config=column_config)

        with right_col:
            st.write('')
            st.write('')
            st.write('')
            column_config={
                'name': st.column_config.TextColumn(label='Player', width=200),
                'position': st.column_config.TextColumn(label='Position', width=90),
                'xg': st.column_config.NumberColumn(label='Expected Goals', width=100),
                'espct': st.column_config.NumberColumn(label='ES xG %', width=70),
                'pppct': st.column_config.NumberColumn(label='PP xG %', width=70),
                'shpct': st.column_config.NumberColumn(label='SH xG %', width=70),
            }
            df_display = df_player_xg[['name', 'position', 'xg', 'espct', 'pppct', 'shpct']]
            components.player_dataframe(df_display, 'xgpct', column_config=column_config)
from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

from db_manager import SQLConnectionManager, DataFrameStore
from config import Tables
from .xg_calculator import XgCalculator

if TYPE_CHECKING:
    from sqlite3 import Connection


"""
Class used to define the different areas used for the shots by location breakdown
"""
@dataclass
class ShootArea:
    top: float
    bottom: float
    left: float
    right: float

    def sql_condition(self) -> str:
        return (
            f'posYToGoal >= {self.bottom} '
            f'AND posYToGoal < {self.top} '
            f'AND posXToGoal >= {self.right} '
            f'AND posXToGoal < {self.left}'
        )


# Definition of all the shooting areas
# The left and right fields are defined as seen from the point of view of the attacking team
SHOOT_AREAS: dict[str, ShootArea] = {
    'Blue Line': ShootArea(top=18.5, bottom=16, right=-15, left=15),
    'Top of Circles': ShootArea(top=16, bottom=10.5, right=-11, left=11),
    'Left Wing': ShootArea(top=16, bottom=10.5, right=11, left=15),
    'Right Wing': ShootArea(top=16, bottom=10.5, right=-15, left=-11),
    'Left Circle': ShootArea(top=10.5, bottom=0, right=3, left=11),
    'Right Circle': ShootArea(top=10.5, bottom=0, right=-11, left=-3),
    'High Slot': ShootArea(top=10.5, bottom=6, right=-3, left=3),
    'Low Slot': ShootArea(top=6, bottom=0, right=-3, left=3),
    'Behind the Net': ShootArea(top=0, bottom=-4, right=-15, left=15),
}


"""
Class that processes the raw data with SQL queries and stores the results in new tables
"""
class DataProcessor:
    # Dictionary that maps every processed table name to the query used to create it
    TABLE_QUERIES = {
        Tables.PROCESSED_GAME: f"""
            SELECT 
                {Tables.RAW_GAME}.game_id, 
                home_team_id, 
                away_team_id, 
                home_score, 
                away_score, 
                is_overtime, 
                home_shot,
                away_shot,
                home_xg,
                away_xg
            FROM {Tables.RAW_GAME}
            INNER JOIN (
                SELECT 
                    game_id, team_id, SUM(xg) AS home_xg, COUNT(*) AS home_shot 
                FROM {Tables.PROCESSED_SHOT} GROUP BY {Tables.PROCESSED_SHOT}.game_id, {Tables.PROCESSED_SHOT}.team_id
            ) game_home_xg ON {Tables.RAW_GAME}.game_id=game_home_xg.game_id AND {Tables.RAW_GAME}.home_team_id=game_home_xg.team_id
            INNER JOIN (
                SELECT
                    game_id, team_id, SUM(xg) AS away_xg, COUNT(*) AS away_shot
                FROM {Tables.PROCESSED_SHOT} GROUP BY {Tables.PROCESSED_SHOT}.game_id, {Tables.PROCESSED_SHOT}.team_id
            ) game_away_xg ON {Tables.RAW_GAME}.game_id=game_away_xg.game_id AND {Tables.RAW_GAME}.away_team_id=game_away_xg.team_id
        """,

        Tables.TEAM_STATS: f"""
            SELECT 
                {Tables.RAW_TEAM}.team_id, 
                {Tables.RAW_TEAM}.name, 
                {Tables.RAW_TEAM}.short_name,
                COUNT({Tables.RAW_TEAM}.team_id) AS gp,
                SUM(gf) AS gf, 
                SUM(ga) AS ga, 
                SUM(sf) AS sf,
                SUM(sa) AS sa,
                SUM(xgf) AS xgf, 
                SUM(xga) AS xga 
            FROM {Tables.RAW_TEAM} INNER JOIN(
                SELECT 
                    home_team_id AS team_id, home_score AS gf, away_score AS ga, home_xg AS xgf, away_xg AS xga, home_shot AS sf, away_shot AS sa
                FROM {Tables.PROCESSED_GAME}
                UNION ALL
                SELECT
                    away_team_id AS team_id, away_score AS gf, home_score AS ga, away_xg AS xgf, home_xg AS xga, away_shot AS sf, home_shot AS sa
                FROM {Tables.PROCESSED_GAME}
            ) all_score ON {Tables.RAW_TEAM}.team_id=all_score.team_id
            GROUP BY {Tables.RAW_TEAM}.team_id
        """,

        Tables.PLAYER_STATS: f"""
            SELECT
                {Tables.RAW_PLAYER}.player_id,
                {Tables.RAW_PLAYER}.first_name, 
                {Tables.RAW_PLAYER}.last_name, 
                {Tables.RAW_PLAYER}.position,
                shot_stats.team_id,
                shot_stats.g,
                shot_stats.esg,
                shot_stats.ppg,
                shot_stats.shg,
                shot_stats.xg,
                shot_stats.esxg,
                shot_stats.ppxg,
                shot_stats.shxg,
                shot_stats.shots,
                games.gp
            FROM {Tables.RAW_PLAYER} 
            INNER JOIN (
                SELECT 
                    player_id,
                    team_id,
                    COUNT(CASE WHEN type='GOAL' THEN 1 END) AS g,
                    COUNT(CASE WHEN type='GOAL' AND sit='EQ' THEN 1 END) AS esg,
                    COUNT(CASE WHEN type='GOAL' AND sit='PP' THEN 1 END) AS ppg,
                    COUNT(CASE WHEN type='GOAL' AND sit='PK' THEN 1 END) AS shg,
                    SUM(xG) AS xg,
                    SUM(CASE WHEN sit='EQ' THEN xG END) AS esxg,
                    SUM(CASE WHEN sit='PP' THEN xG END) AS ppxg,
                    SUM(CASE WHEN sit='PK' THEN xG END) AS shxg,
                    COUNT(*) AS shots
                FROM {Tables.PROCESSED_SHOT}
                GROUP BY player_id, team_id
            ) shot_stats ON {Tables.RAW_PLAYER}.player_id=shot_stats.player_id AND shot_stats.team_id = games.team_id
            INNER JOIN (
                SELECT
                    player_id,
                    team_id,
                    COUNT(*) AS gp
                FROM {Tables.RAW_LINEUP}
                GROUP BY player_id, team_id
            ) games ON {Tables.RAW_PLAYER}.player_id=games.player_id AND shot_stats.team_id = games.team_id
        """,

        Tables.XG_STANDINGS: f"""
            SELECT 
                name,
                SUM(w) AS w,
                SUM(l) AS l,
                SUM(xgf) AS xgf,
                SUM(xga) AS xga
            FROM (
                SELECT home_team_id AS team_id, home_xg AS xgf, away_xg AS xga, home_xg > away_xg AS w, away_xg > home_xg AS l FROM {Tables.PROCESSED_GAME}
                UNION ALL
                SELECT away_team_id AS team_id, away_xg AS xgf, home_xg AS xga, away_xg > home_xg AS w, home_xg > away_xg AS l FROM {Tables.PROCESSED_GAME}
            ) games
            INNER JOIN {Tables.RAW_TEAM} on {Tables.RAW_TEAM}.team_id = games.team_id
            GROUP BY {Tables.RAW_TEAM}.team_id
        """,

        Tables.SHOTS_BREAKDOWN: f"""
            WITH shot_data AS (
                SELECT
                    team_id,
                    type,
                    sit,
                    xG,
                    CASE
                        {'\n'.join(f"WHEN {area.sql_condition()} THEN '{field}'" for field, area in SHOOT_AREAS.items())}
                        ELSE 'Other Locations'
                    END AS location
                FROM {Tables.PROCESSED_SHOT}
            )
            SELECT
                team_id,
                NULL AS sit,
                location,
                COUNT(*) AS shots,
                SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                SUM(xG) AS xg
            FROM shot_data
            GROUP BY team_id, location
            UNION ALL
            SELECT
                team_id,
                sit,
                location,
                COUNT(*) AS shots,
                SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                SUM(xG) AS xg
            FROM shot_data
            GROUP BY team_id, location, sit
            UNION ALL
            SELECT
                team_id,
                NULL AS sit,
                'Total' AS location,
                COUNT(*) AS shots,
                SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                SUM(xG) AS xg
            FROM shot_data
            GROUP BY team_id
            UNION ALL
            SELECT
                team_id,
                sit,
                'Total' AS location,
                COUNT(*) AS shots,
                SUM(CASE WHEN type = 'MISS' THEN 1 ELSE 0 END) AS miss,
                SUM(CASE WHEN type = 'SOG' THEN 1 ELSE 0 END) AS saves,
                SUM(CASE WHEN type = 'POST' THEN 1 ELSE 0 END) AS posts,
                SUM(CASE WHEN type = 'GOAL' THEN 1 ELSE 0 END) AS goals,
                SUM(xG) AS xg
            FROM shot_data
            GROUP BY team_id, sit
        """,

        Tables.POWERPLAY_XG: f"""
            WITH team_game_stats AS (
                SELECT
                    {Tables.RAW_GAME}.game_id,
                    {Tables.RAW_GAME}.home_team_id AS team_id,
                    {Tables.RAW_GAME}.away_team_id AS opponent_id,
                    {Tables.RAW_GAME}.home_pp_time AS pp_time_for,
                    {Tables.RAW_GAME}.away_pp_time AS pp_time_against,
                    COALESCE(SUM(
                        CASE
                            WHEN {Tables.PROCESSED_SHOT}.team_id = {Tables.RAW_GAME}.home_team_id
                            THEN {Tables.PROCESSED_SHOT}.xg ELSE 0
                        END
                    ), 0) AS pp_xg_for,
                    COALESCE(SUM(
                        CASE
                            WHEN {Tables.PROCESSED_SHOT}.team_id = {Tables.RAW_GAME}.away_team_id
                            THEN {Tables.PROCESSED_SHOT}.xg ELSE 0
                        END
                    ), 0) AS pp_xg_against
                FROM {Tables.RAW_GAME}
                LEFT JOIN {Tables.PROCESSED_SHOT}
                    ON {Tables.RAW_GAME}.game_id = {Tables.PROCESSED_SHOT}.game_id
                    AND {Tables.PROCESSED_SHOT}.sit = 'PP'
                GROUP BY
                    {Tables.RAW_GAME}.game_id,
                    {Tables.RAW_GAME}.home_team_id,
                    {Tables.RAW_GAME}.away_team_id,
                    {Tables.RAW_GAME}.home_pp_time,
                    {Tables.RAW_GAME}.away_pp_time

                UNION ALL

                SELECT
                    {Tables.RAW_GAME}.game_id,
                    {Tables.RAW_GAME}.away_team_id AS team_id,
                    {Tables.RAW_GAME}.home_team_id AS opponent_id,
                    {Tables.RAW_GAME}.away_pp_time AS pp_time_for,
                    {Tables.RAW_GAME}.home_pp_time AS pp_time_against,
                    COALESCE(SUM(
                        CASE
                            WHEN {Tables.PROCESSED_SHOT}.team_id = {Tables.RAW_GAME}.away_team_id
                            THEN {Tables.PROCESSED_SHOT}.xg ELSE 0
                        END
                    ), 0) AS pp_xg_for,
                    COALESCE(SUM(
                        CASE
                            WHEN {Tables.PROCESSED_SHOT}.team_id = {Tables.RAW_GAME}.home_team_id
                            THEN {Tables.PROCESSED_SHOT}.xg ELSE 0
                        END
                    ), 0) AS pp_xg_against
                FROM {Tables.RAW_GAME}
                LEFT JOIN {Tables.PROCESSED_SHOT}
                    ON {Tables.RAW_GAME}.game_id = {Tables.PROCESSED_SHOT}.game_id
                    AND {Tables.PROCESSED_SHOT}.sit = 'PP'
                GROUP BY
                    {Tables.RAW_GAME}.game_id,
                    {Tables.RAW_GAME}.away_team_id,
                    {Tables.RAW_GAME}.home_team_id,
                    {Tables.RAW_GAME}.away_pp_time,
                    {Tables.RAW_GAME}.home_pp_time
            )
            SELECT
                {Tables.RAW_TEAM}.team_id,
                {Tables.RAW_TEAM}.name,
                {Tables.RAW_TEAM}.short_name,
                SUM(pp_xg_for) AS pp_xg_for,
                SUM(pp_xg_against) AS pp_xg_against,
                SUM(pp_time_for) AS pp_time_for,
                SUM(pp_time_against) AS pp_time_against
            FROM team_game_stats
            INNER JOIN {Tables.RAW_TEAM} ON {Tables.RAW_TEAM}.team_id=team_game_stats.team_id
            GROUP BY team_game_stats.team_id
        """
    }


    def __init__(self, connection_manager: SQLConnectionManager, df_store: DataFrameStore) -> None:
        self._connection_manager = connection_manager
        self._df_store = df_store


    """
    Returns a boolean value that indicates whether the processed data are already present in the database
    The app will force process the data regardless of the command line if processed data are not available
    """
    @classmethod
    def processed_data_in_db(cls, df_store: DataFrameStore) -> bool:
        return all(df_store.table_has_data(table_name) for table_name in cls.TABLE_QUERIES)


    """
    Delete the current table holding the data and creates a new one based on the query parameter
    Given the relative small size of the dataset, this is efficient enough and much simpler than
    updating the table when the database receives new raw data.
    """
    def _create_table_from_query(self, conn: Connection, table_name: str, query: str) -> None:
        conn.execute(f'DROP TABLE IF EXISTS {table_name};')
        conn.execute(f'CREATE TABLE IF NOT EXISTS {table_name} AS {query};')


    """
    Loop through the TABLE_QUERIES dictionary to create all the tables one by one
    """
    def _create_all_tables(self) -> None:
        with self._connection_manager.get_connection() as conn:
            for table_name, query in self.TABLE_QUERIES.items():
                print(f'Creating table {table_name}')
                self._create_table_from_query(conn, table_name, query)


    """
    Calculate the expected goal value of every shot and then creates all the processed data tables
    """
    def generate_tables(_self, season: int) -> None:
        print('Calculating expected goals')
        xg_calc = XgCalculator(_self._df_store)
        xg_calc.calculate_xg(season)

        _self._create_all_tables()
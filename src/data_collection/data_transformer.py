import pandas as pd

"""
Class the handles the payload from the API endpoints and transforms then into data that can
be stored in tables
"""
class DataTransformer:
    GAME_COLUMNS = ['game_id', 'home_team_id', 'away_team_id', 'home_score', 'away_score', 'is_overtime', 'home_pp_time', 'away_pp_time']
    SHOT_COLUMNS = ['game_id', 'team_id', 'pid', 'sec', 'time', 'type', 'sit', 'posX', 'posY']
    GK_ACTION_COLUMNS = ['game_id', 'teamId', 'time', 'action']
    LINEUP_COLUMNS = ['game_id', 'team_id', 'player_id']


    def transform_games(self, all_game_data: list[dict]) -> pd.DataFrame:
        games = [
            {
                'game_id': game_data['overview']['gameId'], 
                'home_team_id': game_data['overview']['homeTeamId'],
                'away_team_id': game_data['overview']['awayTeamId'],
                'home_score': game_data['overview']['homeTeamResult'], 
                'away_score': game_data['overview']['awayTeamResult'],
                'is_overtime': game_data['overview']['isOvertime'],
                'home_pp_time': game_data['teamStatsHome']['ppt'],
                'away_pp_time': game_data['teamStatsAway']['ppt'],
            }
            for game_data in all_game_data
        ]
        return pd.DataFrame(games, columns=self.GAME_COLUMNS)


    def transform_shots(self, all_game_data: list[dict]) -> pd.DataFrame:
        home_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['homeTeamId'], **shot} 
            for game_data in all_game_data 
            if 'shotsHome' in game_data
            for shot in game_data['shotsHome']
        ]
        away_shots = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['awayTeamId'], **shot} 
            for game_data in all_game_data 
            if 'shotsAway' in game_data
            for shot in game_data['shotsAway']
        ]

        # The EQ / PP / SH in the sit field is given from the point of view of the home team
        # => Modify the list of away shots to give the situation from a point of view of the team taking the shot
        df_shots_home = pd.DataFrame(home_shots, columns=self.SHOT_COLUMNS)
        df_shots_away = pd.DataFrame(away_shots, columns=self.SHOT_COLUMNS)
        df_shots_home = df_shots_home.rename(columns={'pid': 'player_id'})
        df_shots_away = df_shots_away.rename(columns={'pid': 'player_id'})
        df_shots_away['sit'] = df_shots_away['sit'].replace({'PP': 'PK', 'PK': 'PP'})
        df_shots = pd.concat([df_shots_home, df_shots_away])
        return df_shots


    def transform_goalkeeper_changes(self, all_game_data: list[dict]) -> pd.DataFrame:
        # Extract 'in' and 'out' actions from the actions data to get empty net time to create the is_en variable
        # Format of the actions field:
        # 'actions': [
        #   {
        #       'third': '1',
        #       'actions': [
        #           'teamId': unique ID of the team that did the action
        #           'action': 'goal' / 'faul' / 'in' / 'out',
        #           'time': game time as a string (ex: '4724' = 47 minutes 24 seconds)
        #       ]
        #   },
        #   ... (same for 2nd and 3rd period) ...
        # ]
        gk_actions = [
            {'game_id': game_data['overview']['gameId'], **action}
            for game_data in all_game_data
            if 'actions' in game_data 
            for actions_by_period in game_data['actions']
            for action in actions_by_period['actions']
            if action['action'] in ['in', 'out']
        ]
        return pd.DataFrame(gk_actions, columns=self.GK_ACTION_COLUMNS)


    def transform_lineups(self, all_game_data: list[dict]) -> pd.DataFrame:
        # Extract the list of players that played in the game from the lineup fields
        home_players = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['homeTeamId'], 'player_id': player['playerId']}
            for game_data in all_game_data 
            for line in game_data['lineupHome'] 
            for player in line['players']
        ]
        away_players = [
            {'game_id': game_data['overview']['gameId'], 'team_id': game_data['overview']['awayTeamId'], 'player_id': player['playerId']}
            for game_data in all_game_data 
            for line in game_data['lineupAway'] 
            for player in line['players']
        ]
        return pd.DataFrame(home_players + away_players, columns=self.LINEUP_COLUMNS)
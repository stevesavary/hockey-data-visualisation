# Hockey Data Visualisation

This project provides data visualisation tools for the National League, the highest level of hockey in Switzerland. It relies on data obtained from the API at [www.nationalleague.ch](https://www.nationalleague.ch) and an expected goals model developed specifically from national league data. The model's methodology, training data, feature engineering and evaluation are documented separately at [github.com/stevesavary/hockey-xg-model](https://github.com/stevesavary/hockey-xg-model).

This project was developed using Python 3.14.8, streamlit 1.58.0 and matplotlib 3.10.8

## Installation

#### Clone the repository
```bash
git clone git@github.com:stevesavary/hockey-data-visualisation.git
```

#### Create a virtual environment
**Windows (PowerShell)**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Linux / macOS**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### Install dependencies
```bash
python -m pip install -r requirements.txt
```

## Usage

#### Run
```bash
streamlit run ./src/main.py -- [OPTION]
```

#### Command Line Options

| Option | Description |
|---|---|
| `--get-all` | Download all data from the API |
| `--update` | Download game data that are not yet in the database from the API |
| `--process` | Preprocess the raw data into visualisation data |

#### Examples

```bash
streamlit run ./src/main.py
```
Displays the data without any download and processing

```bash
streamlit run ./src/main.py -- --get-all
```
Download, processes and displays the data

```bash
streamlit run ./src/main.py -- --process
```
Processes and displays the data

## Data Ingestion

The project uses one SQLite database for each season that can be displayed. The databases are stored in the db folder.

### API

The API at [www.nationalleague.ch](https://www.nationalleague.ch) provides a list of teams, players and shot data for every single game played. Unfortunately, there is no endpoint to access an entire season worth of data, they have to be downloaded game by game from:

```
https://www.nationalleague.ch/api/games/{game-id}
```

Where `{game-id}` is a string of format `SSSS1105000XXX`, with `SSSS` representing the season and `XXX` the single game ID within the season. For example, 20231105000006 represents game 006 of the 2022-23 season.

The list of teams and players can be downloaded from:

```
https://www.nationalleague.ch/api/teams?season=SSSS
https://www.nationalleague.ch/api/player?season=SSSS
```

Where `SSSS` is the year in which the season ends (i.e. 2027 represents the 2026-27 season).

### Raw Data

#### Game Endpoint

The game API endpoint provides a JSON structure of the following format:

```json
{
    "overview": {
        "gameId": "SSSS1105000XXX",
        "homeTeamId": "AAAAAA",
        "awayTeamId": "BBBBBB",
        (...)
    },
    "actions": [...],
    "shotsHome": [...],
    "shotsAway": [...],
    "lineupHome": [
        {
            "line": "1",
            "players": [
                {
                    "playerId": "AAAAAA",
                    (...)
                },
                (...)
            ]
        },
        (...)
    ],
    "lineupAway": [...],
    "teamStatsHome": {
        "ppt": 1234,
        (...)
    },
    "teamStatsAway": {...},
    (...)
}
```

Where `shotsHome` and `shotsAway` list the shots taken by the home and visiting team respectively. These are lists containing every single individual shot while providing the following data:

| Key | Value Description |
|---|---|
| `pid` | The ID of the player taking the shot |
| `sec` | The period in which the shot was taken |
| `time` | The game time (in seconds) at which the shot was taken |
| `sit` | The game situation. The possible values are "PP", "PK" and "EQ" (from the point of view of the home team). |
| `type` | The result of the shot. The possible values are "BLOCK", "MISS", "SOG", "POST" and "GOAL" |
| `posX` | The X coordinate from which the shot was taken. 0 represents the right board and 30 the left board (from the point of view of the attacking team) |
| `posY` | The Y coordinate from which the shot was taken. 0 represents the end board, the goal line is at Y=4 and the blue line at Y=24 |

Note that the value in the `sit` field must be converted to reflect the situation from the point of view of the team taking the shot.

There is no field for empty net situations. However, the `actions` field from the main JSON structure provides a list of goal scored, penalties and goalkeeper changes that can be used to retrieve this information. It contains, among others, the following fields:

| Key | Value Description |
|---|---|
| `teamId` | The ID of the team that took the action |
| `time` | The game time at which the action happened (a string indicating the minutes and seconds, for example "1234" means 12 minutes and 34 seconds) |
| `action` | The action that took place. Possible values are "goal", "faul", "out" (a goalkeeper comes out) and "in" (a goalkeeper goes in) |

`lineupHome` and `lineupAway` contain the list of players suiting up for the home and visiting team respectively. They both contain 5 items: the goalkeepers and all 4 lines, which themselves hold player lists. It is used to get the players' total games played.

`teamStatsHome` and `teamStatsAway` contain team statistics, including the field `ppt`, which holds the team's power play time expressed in seconds.

#### Teams Endpoint

The teams API endpoint returns a JSON structure that holds a list of all teams:

```json
[
    {
        "teamId": "AAAAAA",
        "shortName": "ABC",
        "name": "XYZ",
        (...)
    },
    (...)
]
```

The fields of interest are:

| Key | Value Description |
|---|---|
| `teamId` | The ID of the team |
| `shortName` | The abbreviation of the team's name |
| `name` | The team's full name |

#### Players Endpoint

The player endpoint returns a list of all players:

```json
[
    {
        "playerId": "AAAAAA",
        "firstName": "ABC",
        "lastName": "XYZ",
        "position": "defender",
        (...)
    },
    (...)
]
```

The fields of interest are:

| Key | Value Description |
|---|---|
| `playerId` | The ID of the player |
| `firstName` | The player's first name |
| `lastName` | The player's last name |
| `position` | The player's position. Possible values are "goalkeeper", "defender" and "forwarder" |

For the `position` field, only the capitalised first letter is stored in the database.

## Data Processing

Data processing consists of two steps: adding expected goals (plus a few other fields used by the expected goals model) to the raw shot data, then running SQL queries on the existing tables to obtain new ones with the advanced statistics we want to display. Every table in the database is prefixed with `raw_` or `processed_` to indicate whether its content comes straight from the API or has gone through the processing queries.

## Visualisation

The sidebar includes a dropdown list of available seasons and a navigation menu that gives access to four pages:

- Shots Analysis
- Team Stats
- Special Teams
- Player Stats

### Shots Analysis Page

The shots analysis page provides information about the quantity and quality of shots. Data can be filtered by team or by strength (Even Strength, Power Play or Shorthanded). The page includes the following visualisation tools:

#### Shots Heat Map
This heat map uses a green-yellow-red colour scheme and is based on the amount of shots, i.e. red areas show where more shots are taken from.

#### Expected Goals per Shot Heat Map
It uses the same colour scheme as the shots heat map, but is based on expected goals per shot. Red areas indicate that a shot taken from there is much more likely to result in a goal than a shot taken from an uncoloured area.

#### Expected Goals Distribution Bar Chart
In this chart, shots are grouped in 0.025 xG wide bins according to their expected goals value. The height of the bar shows how many shots had an xG value that fit in the corresponding bin. The orange and blue areas show shots that resulted in goals and non-goals respectively.

#### Distance vs Expected Goals Scatter Plot
Every shot is plotted according to its distance to the centre of the net in metres (X-axis) and its expected goal value (Y-axis). Shots that resulted in goals are represented by red dots, while shots that failed to score are shown in blue.

#### Shots Breakdown Table
This table shows how many shots resulted in missed, saves, posts and goals, as well as expected goals data broken down by areas where the shot was taken from. The areas are defined as:

| Name | X Range | Y Range |
|---|---|---|
| `Blue Line` | -15 to 15 | 16 to 18.5 |
| `Top of Circles` | -11 to 11 | 10.5 to 16 |
| `Left Wing` | 11 to 15 | 10.5 to 16 |
| `Right Wing` | -15 to -11 | 10.5 to 16 |
| `Left Circle` | 3 to 11 | 0 to 10.5 |
| `Right Circle` | -11 to -3 | 0 to 10.5 |
| `High Slot` | -3 to 3 | 6 to 10.5 |
| `Low Slot` | -3 to 3 | 0 to 6 |
| `Behind the Net` | -15 to 15 | -4 to 0 |

The coordinates are in metres, and the origin is the centre of the net. The side boards are at `x=-15` and `x=15`, the backboard at `y=-4`, the blue line at `y=18.5` and the top of the faceoff circles at y=`10.5`. The faceoff dots are at coordinates `(-7, 6)` and `(7,6)`.

#### Expected Goals per 100 Shots Bar Chart

This chart offers a visualisation of the `xG / 100 Shots` column from the shots breakdown table.

### Team Stats Page

The team stats page shows team comparison plots and charts:

#### Expected Goals For vs Expected Goals Against Scatter Plot
Every team is plotted according to its xG for per game and expected goals against per game. Two dotted lines indicate the league averages.

#### Shots per Game vs Expected Goals per 100 Shot Scatter Plot
Every team is plotted according to its shots per game and xG per 100 shots. Two dotted lines indicate the league averages.

#### Expected Goal Difference per Team Horizontal Bar Chart
This chart shows every team's expected goal difference, ranked by expected goal difference (i.e. total expected goals for minus total expected goals against). Teams with a positive expected goal difference appear in green, teams with a negative expected goal difference appear in red.

#### Actual Goal Difference vs Expected Goal Difference Connected Dot Plot
This plot provides a visualisation of each team's actual goal difference (blue dot) versus its expected goal difference (orange dot). Green connectors mean that the team is outperforming its expected goal difference while red connectors show teams that are underperforming.

#### Actual Goals vs Expected Goals Table
A table of that recapitulates every team's actual and expected goals scored, allowed, and goal difference. Teams can be ranked by clicking on the column headers.

#### Expected Standings
The league standings according to expected goals. Teams that have more expected goals than their opponent during a given game are awarded a win. This approach is intended to provide a simplified indication of team performance rather than a prediction of actual league standings. Note that ties are not counted. The reason for this decision is that the only situation where it could potentially happen is when shot statistics are not recorded during a game. Teams are ranked by wins, then by goal difference.

### Special Teams Page

The special teams page analysis the teams' power play and penalty killing performances in terms of expected goals through two plots and two tables:

#### Power Play Time per xG For vs Shorthanded Time per xG Against Scatter Plot
Each team is plotted according to the power play time it takes them to create one xG (X-axis) and the shorthanded time it takes their opponents to create on xG (Y-axis). Two dotted lines show the league averages.

#### PP Expected Goals For per 60 Minutes vs PP Expected Goals Against per 60 Minutes Connected Dot Plot
This plot offers a visualisation of each team's power play and penalty kill performance by plotting their power play xG per 60 minutes (blue dots) against versus their opponents power play xG per 60 minutes (orange dots). The connector is green if the team creates more xG in 60 minutes of power play than they concede xG per 60 minutes of penalty kill, and red otherwise.

#### Power Play Expected Goals For Table
This table shows how much power play time each team needs to create one xG.

#### Power Play Expected Goals Against Against Table
This table shows how much penalty kill time each takes to concede one xG.

### Player Stats Page
The player stats page shows individual players' expected goals statistics. Data can be filtered by team or by strength (Even Strength, Power Play or Shorthanded). The page includes the following visualisation tools:

#### Actual Goals vs Expected Goals for Every Player Scatter Plot
A scatter plot of every single player's expected goal total (X-axis) versus its actual goal total (Y-axis). Labels appear next to dot that are top 8 in either actual goals or expected goals, the 15 players that are the furthest away from the x=y line, and the top 10 players in actual goals times expected goals (scaled to account for range difference) to show more labels in the top right corner. The x=y line is also displayed.

#### Shots per Game vs Expected Goals per 100 Shot Scatter Plot
This plot shows every single player's shots per game (X-axis) vs his xG per 100 shots total (Y-axis), a good way to distinguish between volume shooters and efficient shooters. Labels are given with the same logic as the actual goals vs expected goals scatter plot, to the top 8 in either shots per game or expected goals per 100 shots, the 15 players that are the furthest away from the x=y line, and the top 10 players in shots per game times expected goals per 100 shots scaled.

#### Actual Goals vs Expected Goals Table
Every player ranked by his actual goals over his expected goals. The table is sortable by clicking on the column headers, and provides a dropdown filter to show only forwards, defensemen or goaltenders.

#### Expected Goals by Strength Breakdown Table
Every player's proportion of his expected goals total obtained at even strength, on the power play and shorthanded. The table is sortable by clicking on the column headers, and provides a dropdown filter to show only forwards, defensemen or goaltenders.

## Future Work

An interesting feature that could receive its own page is goaltending statistics. The API does not directly provide information on the goaltender who faced a specific shot, but it is retrievable from the team lineups and the goalkeeper changes. Possible visualisation tools include a scatter plot or a horizontal bar chart of goals allowed versus expected goals against, with split by area where the shots came from, and a chart of performance by shot difficulty.

An individual player page could also be an interesting addition, as at the moment player statistics are only available through the player stats page and don't allow for easy analysis of a single player's performance.
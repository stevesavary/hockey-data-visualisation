# Hockey Data Visualisation

This project provides data visualisation tools for the National League, the highest level of hockey in Switzerland. It relies on data obtained from the API at [www.nationalleague.ch](https://www.nationalleague.ch) and the expected goals model trained in [github.com/stevesavary/hockey-xg-model](https://github.com/stevesavary/hockey-xg-model).

This project was developped using Python 3.14.8, streamlit 1.58.0 and matplotlib 3.10.8

## Installation

#### Clone the repository
```bash
git clone git@github.com:stevesavary/nl-data.git
```

#### Create a virtual environment
```bash
cd hockey-data-visualisation
python -m venv venv
venv\Scripts\activate (Windows) or source venv/bin/activate (Linux)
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

#### Game Endpont

The game API endpoint provides a JSON structures of the following format:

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

There is no field for empty net situations. However, the `actions` field from the main JSON structure provides a list of goal scored, penalties and goalkeeper changes that can be used to retrieve this information. Its contains, among others, the following fields:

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
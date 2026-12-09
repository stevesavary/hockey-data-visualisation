# Hockey Data Visualisation

This project provides data visualisation tools for the National League, the highest level of hockey in Switzerland. It relies on data obtained from the API at [www.nationalleague.ch](https://www.nationalleague.ch) and the expected goals model trained in [github.com/stevesavary/hockey-xg-model](https://github.com/stevesavary/hockey-xg-model).

This project was developped using Python 3.14.4, streamlit 1.58.0 and matplotlib 3.11.2

## Installation

#### Clone the repository
```bash
git clone git@github.com:stevesavary/nl-data.git
```

#### Create a virtual environment
```bash
cd nl-xg-model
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
streamlit run .\src\main.py -- [OPTION]
```

#### Command Line Options

| Option | Description |
|---|---|
| `--api` | Download all data from the public API |
| `--process` | Preprocess the raw data into visualisation data |

#### Examples

```bash
streamlit run .\src\main.py
```
Displays the data without any download and processing

```bash
streamlit run .\src\main.py -- --api
```
Download, processes and displays the data

```bash
streamlit run .\src\main.py -- --process
```
Processes and displays the data
from scraping import scrap_teams

TEAMS_API = "https://www.nationalleague.ch/api/teams"


def main():
    df = scrap_teams(TEAMS_API)
    print(df)


if __name__ == '__main__':
    main()
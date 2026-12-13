"""Download team and player game logs (regular season) from NBA.com via nba_api."""
import sys, time
from pathlib import Path
import pandas as pd
from nba_api.stats.endpoints import leaguegamelog

SEASONS = ["2021-22", "2022-23", "2023-24", "2024-25", "2025-26"]
out = Path(sys.argv[1])

for kind, name in [("T", "team_games"), ("P", "player_games")]:
    frames = []
    for season in SEASONS:
        for attempt in range(3):
            try:
                df = leaguegamelog.LeagueGameLog(
                    season=season, season_type_all_star="Regular Season",
                    player_or_team_abbreviation=kind, timeout=60).get_data_frames()[0]
                break
            except Exception as e:
                print(season, kind, "attempt", attempt + 1, type(e).__name__)
                time.sleep(10)
        else:
            sys.exit(f"failed: {season} {kind}")
        df.insert(0, "SEASON", season)
        print(season, kind, df.shape, df.GAME_DATE.min(), df.GAME_DATE.max(), df.GAME_ID.nunique())
        frames.append(df)
        time.sleep(3)
    pd.concat(frames).to_csv(out / f"{name}.csv", index=False)

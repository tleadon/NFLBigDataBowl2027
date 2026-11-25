"""Shared data access. Every notebook should load data through here so the
cleaning rules below are applied once and consistently.

Cleaning rules (found in the data audit, notebooks/01_data_audit.ipynb):
- Raw CSVs encode missing values as "NA" -> handled in convert_to_parquet.py.
- player_play includes PRE and POST season games; the competition is about
  regular-season performance, so `player_play()` defaults to REG only.
- Some drill names are inconsistent spellings of the same drill
  (e.g. PASS_PRO-MIRROR_DRILL vs PASS_PRO_MIRROR_DRILL) -> normalized here.
- combine_tracking contains BALL rows -> dropped by default. Despite the data
  page, their nfl_id is not null: it's the drilling player's id.
- Combine `dis` is roughly the squared step distance, not the step; don't use it.
- 2025 Combine tracking is a different export (2023-24 positions/speeds are
  quantized, 2025 aren't), so compare drill metrics within (drill, year).
- `a` is an unsigned magnitude (never negative) in both combine and game
  tracking; it cannot distinguish braking from accelerating. Derive signed
  acceleration from smoothed speed instead.
"""
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
PARQUET = Path(os.environ.get("BDB_PARQUET_DIR", ROOT / "data" / "parquet"))  # overridable for Kaggle

DRILL_NAME_FIXES = {
    "PASS_PRO-MIRROR_DRILL": "PASS_PRO_MIRROR_DRILL",
    "LINE": "LINE_DRILL",
    "SPEED_OUT_LEFT": "SPEED_OUT_ROUTE_LEFT",
    "OVER_THE_SHOULDER_ADJUST": "OVER_SHOULDER_ADJUST",
}

POSITION_GROUPS = {
    "WR": ["WR"],
    "TE": ["TE"],
    "OL": ["T", "G", "C"],
    "DL": ["DT", "DE", "NT", "OLB"],
    "DB": ["CB", "SS", "FS", "DB"],
}


def path(table: str) -> str:
    return (PARQUET / f"{table}.parquet").as_posix()


def connect() -> duckdb.DuckDBPyConnection:
    """DuckDB connection with cleaned views registered:
    players, combine_results, career, games, player_play (REG only),
    player_play_all, combine_tracking (players only, names normalized),
    game_tracking (all seasons).
    """
    con = duckdb.connect()
    for t in ["players", "combine_results", "games"]:
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM '{path(t)}'")
    con.execute(f"CREATE VIEW career AS SELECT * FROM '{path('player_career_successes')}'")

    con.execute(f"""
        CREATE VIEW player_play_all AS
        SELECT pp.*, g.season, g.season_type, g.week
        FROM '{path('player_play')}' pp JOIN games g USING (game_id)
    """)
    con.execute("CREATE VIEW player_play AS SELECT * FROM player_play_all WHERE season_type = 'REG'")

    fixes = " ".join(f"WHEN '{k}' THEN '{v}'" for k, v in DRILL_NAME_FIXES.items())
    con.execute(f"""
        CREATE VIEW combine_tracking AS
        SELECT * REPLACE (CASE drill_name {fixes} ELSE drill_name END AS drill_name)
        FROM '{path('combine_tracking')}'
        WHERE entity_type = 'PLAYER'
    """)
    con.execute(f"CREATE VIEW game_tracking AS SELECT * FROM read_parquet('{PARQUET.as_posix()}/game_tracking_*.parquet')")
    return con

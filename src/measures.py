"""Per-player measures, with the exact definitions frozen in HYPOTHESES.md.
Shared by the writeup figures and the public notebook so every number is
computed one way. All functions return a DataFrame keyed by nfl_id.

Speeds are in yd/s unless a column name ends in _mph.
"""
import numpy as np
import pandas as pd

import data
import kinematics as km
import scouting

MPH = 2.04545
VERTICAL_ROUTES = ("GO", "POST", "CORNER", "WHEEL")


def top_third(x) -> float:
    """Mean of the top third of per-play maxima (Statcast Sprint Speed style)."""
    x = np.sort(np.asarray(x))[::-1]
    return x[: max(1, len(x) // 3)].mean()


def forty_top(con) -> pd.DataFrame:
    """Tracked 40 top speed: max provided `s` across the player's 40 reps (Amendment 1)."""
    return con.execute("""SELECT nfl_id, MAX(s) AS forty_top FROM combine_tracking
                          WHERE drill_type = 'FORTY_YARD_DASH' GROUP BY 1""").df()


def gauntlet_top(con) -> pd.DataFrame:
    """WR gauntlet top speed while crossing the field, before the turn upfield;
    mean over reps (Amendment 1)."""
    g = con.execute("""SELECT event_id, nfl_id, time, x, y, s FROM combine_tracking
                       WHERE drill_type = 'SKILL_DRILLS_WR' AND drill_name = 'GAUNTLET_DRILL'
                       ORDER BY event_id, time""").df()
    rows = []
    for _, r in g.groupby("event_id"):
        k = km.smooth_track(r.x.to_numpy(), r.y.to_numpy())
        s = r.s.to_numpy()
        i0 = int(np.argmax(k["speed"] > 3))
        t = np.where(np.abs(k["heading"] - k["heading"][i0]) > 45)[0]
        t = t[t > i0]
        rows.append({"nfl_id": r.nfl_id.iloc[0], "cross_top": s[: t[0] if len(t) else len(s)].max()})
    return pd.DataFrame(rows).groupby("nfl_id").cross_top.mean().rename("gauntlet_top").reset_index()


def wr_route_maxima(con) -> pd.DataFrame:
    """Per-route max speed after the snap for WR regular-season routes
    (frames with s > 12 yd/s dropped as sensor spikes)."""
    return con.execute("""
        WITH routes AS (SELECT pp.game_id, pp.play_id, pp.nfl_id, pp.route_ran FROM player_play pp
                        JOIN players p USING (nfl_id) WHERE p.nfl_position = 'WR' AND pp.route_ran IS NOT NULL),
             snap AS (SELECT game_id, play_id, nfl_id, MIN(time) AS t_snap FROM game_tracking
                      WHERE event = 'ball_snap' GROUP BY 1, 2, 3)
        SELECT r.nfl_id, r.route_ran, MAX(gt.s) AS play_max
        FROM routes r JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = r.game_id AND gt.play_id = r.play_id AND gt.nfl_id = r.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY r.nfl_id, r.game_id, r.play_id, r.route_ran""").df()


def wr_game_speed(con, pm: pd.DataFrame | None = None) -> pd.DataFrame:
    """WR in-game top speed over all routes (>= 50; Amendment 1) and over
    vertical routes (>= 20; exploratory deep-route measure used in the WR+DB pooling)."""
    pm = wr_route_maxima(con) if pm is None else pm
    n = pm.groupby("nfl_id").size()
    pm = pm[pm.nfl_id.isin(n[n >= 50].index)]
    out = pm.groupby("nfl_id").play_max.agg(top_third).rename("game_top").to_frame()
    v = pm[pm.route_ran.isin(VERTICAL_ROUTES)]
    nv = v.groupby("nfl_id").size()
    out["deep_top"] = v[v.nfl_id.isin(nv[nv >= 20].index)].groupby("nfl_id").play_max.agg(top_third)
    return out.reset_index()


def db_game_speed(con) -> pd.DataFrame:
    """DB top speed on coverage snaps with pass_length >= 15 (>= 20 plays; Amendment 4)."""
    pm = con.execute("""
        WITH cov AS (SELECT pp.game_id, pp.play_id, pp.nfl_id FROM player_play pp JOIN players p USING (nfl_id)
                     WHERE p.nfl_position IN ('CB', 'SS', 'FS', 'DB') AND pp.coverage_assignment IS NOT NULL
                       AND pp.pass_length >= 15),
             snap AS (SELECT game_id, play_id, nfl_id, MIN(time) AS t_snap FROM game_tracking
                      WHERE event = 'ball_snap' GROUP BY 1, 2, 3)
        SELECT c.nfl_id, MAX(gt.s) AS play_max FROM cov c JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = c.game_id AND gt.play_id = c.play_id AND gt.nfl_id = c.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY c.nfl_id, c.game_id, c.play_id""").df()
    n = pm.groupby("nfl_id").size()
    return pm[pm.nfl_id.isin(n[n >= 20].index)].groupby("nfl_id").play_max.agg(top_third).rename("deep_top").reset_index()


def scout_speed(con) -> pd.DataFrame:
    """Scout top_speed score (mean polarity) for WRs (Amendment 3 tags) and DBs
    (Amendment 4 revised re-tag)."""
    names = con.execute("SELECT nfl_id, display_name FROM players").df()
    wr = scouting.load_wr_tags().drop(columns="nfl_id", errors="ignore") \
        .merge(names, left_on="player", right_on="display_name")
    db = pd.read_csv(scouting.EXTERNAL / "scout_tags_db_speed_v2.csv")
    t = pd.concat([wr[["nfl_id", "trait", "polarity"]], db[["nfl_id", "trait", "polarity"]]])
    t = t[t.trait == "top_speed"]
    return t.groupby("nfl_id").polarity.mean().rename("scout_speed").reset_index()

"""Player card: everything we know about one prospect, with ranks within his
position group. Built for checking names quickly (e.g. players a scout or
coach brings up).

Usage:
    python src/player_card.py "Puka Nacua"
    python src/player_card.py nacua            # partial, case-insensitive match
    python src/player_card.py "Anthony Johnson/CB"   # disambiguate by position
    python src/player_card.py --rebuild        # recompute the cached metrics table

All metrics are computed once for all 510 players and cached in
data/cache/player_metrics.parquet (git-ignored). Definitions follow the
notebooks: 40 top speed and gauntlet speed (03), burst tau (04), in-game
measures (03, 04), scouting scores (05, 06).
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data  # noqa: E402
import kinematics as km  # noqa: E402
import scouting  # noqa: E402

warnings.filterwarnings("ignore")
CACHE = data.ROOT / "data" / "cache" / "player_metrics.parquet"
MPH = 2.04545
GROUP_OF = {p: g for g, ps in data.POSITION_GROUPS.items() for p in ps}

# metric -> (label, unit, higher_is_better)
METRICS = {
    "forty": ("40-yard dash (official)", "s", False),
    "ten_yd_split": ("10-yard split (official)", "s", False),
    "three_cone": ("3-cone (official)", "s", False),
    "short_shuttle": ("Short shuttle (official)", "s", False),
    "vertical": ("Vertical (official)", "in", True),
    "broad_jump": ("Broad jump (official)", "in", True),
    "forty_top_mph": ("40 top speed (tracked)", "mph", True),
    "burst_tau": ("40 burst τ (tracked; lower = more explosive)", "s", False),
    "gauntlet_top_mph": ("Gauntlet top speed while catching (tracked)", "mph", True),
    "game_top_mph": ("In-game top speed (top third of per-play maxima)", "mph", True),
    "sep_resid": ("WR/TE separation vs. context (yd)", "yd", True),
    "get_off": ("DL get-off, median", "s", False),
    "pressure_rate": ("DL pressure rate (pass plays)", "%", True),
    "pressure_allowed_rate": ("OL pressure allowed rate", "%", False),
}


def _top_third(x):
    x = np.sort(np.asarray(x))[::-1]
    return x[: max(1, len(x) // 3)].mean()


def build_metrics() -> pd.DataFrame:
    con = data.connect()
    p = con.execute("""
        SELECT p.nfl_id, p.display_name, p.nfl_position, p.draft_year, p.draft_round, p.draft_overall_pick,
               p.college_name, cr.combine_height, cr.combine_weight, cr.forty, cr.ten_yd_split, cr.three_cone,
               cr.short_shuttle, cr.vertical, cr.broad_jump, cr.ngs_athleticism_score,
               c.career_games_started, c.career_offensive_snaps, c.career_defensive_snaps, c.pro_bowl_original_ballot
        FROM players p LEFT JOIN combine_results cr USING (nfl_id) LEFT JOIN career c USING (nfl_id)""").df()
    p["group"] = p.nfl_position.map(GROUP_OF)

    # Combine tracking: 40 top speed and burst tau
    reps = con.execute("""SELECT event_id, nfl_id, time, s FROM combine_tracking
                          WHERE drill_type = 'FORTY_YARD_DASH' ORDER BY event_id, time""").df()
    rows = []
    for _, g in reps.groupby("event_id"):
        s = g.s.to_numpy()
        b = km.fit_burst(s)
        rows.append({"nfl_id": g.nfl_id.iloc[0], "top": s.max(), "tau": b["tau"] if b else np.nan})
    f = pd.DataFrame(rows).groupby("nfl_id").agg(forty_top_mph=("top", "max"), burst_tau=("tau", "mean"))
    f["forty_top_mph"] *= MPH

    # Gauntlet top speed while crossing the field (before the turn upfield)
    gdf = con.execute("""SELECT event_id, nfl_id, time, x, y, s FROM combine_tracking
                         WHERE drill_name = 'GAUNTLET_DRILL' ORDER BY event_id, time""").df()
    rows = []
    for _, g in gdf.groupby("event_id"):
        if len(g) < 9:
            continue
        k = km.smooth_track(g.x.to_numpy(), g.y.to_numpy())
        s = g.s.to_numpy()
        i0 = int(np.argmax(k["speed"] > 3))
        t = np.where(np.abs(k["heading"] - k["heading"][i0]) > 45)[0]
        t = t[t > i0]
        rows.append({"nfl_id": g.nfl_id.iloc[0], "top": s[: t[0] if len(t) else len(s)].max()})
    ga = pd.DataFrame(rows).groupby("nfl_id").top.mean().mul(MPH).rename("gauntlet_top_mph")

    # In-game top speed over all regular-season snaps (>= 50)
    pm = con.execute("""
        WITH snap AS (SELECT game_id, play_id, nfl_id, MIN(time) AS t_snap FROM game_tracking
                      WHERE event = 'ball_snap' GROUP BY 1, 2, 3)
        SELECT gt.nfl_id, MAX(gt.s) AS play_max
        FROM player_play pp JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = pp.game_id AND gt.play_id = pp.play_id AND gt.nfl_id = pp.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY gt.nfl_id, gt.game_id, gt.play_id""").df()
    n = pm.groupby("nfl_id").size()
    game_top = pm[pm.nfl_id.isin(n[n >= 50].index)].groupby("nfl_id").play_max.agg(_top_third).mul(MPH).rename("game_top_mph")

    # WR/TE separation residual (route, pass length, coverage context; >= 50 routes)
    sep = con.execute("""
        SELECT pp.nfl_id, pp.separation_at_pass_forward AS sep, pp.route_ran, pp.pass_length, pp.team_coverage_man_zone AS cov
        FROM player_play pp JOIN players p USING (nfl_id)
        WHERE p.nfl_position IN ('WR', 'TE') AND pp.separation_at_pass_forward IS NOT NULL AND pp.route_ran IS NOT NULL
          AND pp.pass_length IS NOT NULL AND pp.team_coverage_man_zone IS NOT NULL""").df()
    sep["resid"] = smf.ols("sep ~ C(route_ran) + pass_length + C(cov)", sep).fit().resid
    ns = sep.groupby("nfl_id").size()
    sep_r = sep[sep.nfl_id.isin(ns[ns >= 50].index)].groupby("nfl_id").resid.mean().rename("sep_resid")

    # DL get-off and pressure rate (>= 100 snaps with get-off)
    dl = con.execute("""
        SELECT pp.nfl_id, pp.player_get_off AS get_off, pp.pass_result IS NOT NULL AS pass_play,
               (pp.time_to_pressure IS NOT NULL OR pp.time_to_qb_hurry IS NOT NULL OR pp.sack > 0) AS pressure
        FROM player_play pp WHERE pp.player_get_off IS NOT NULL""").df()
    nd = dl.groupby("nfl_id").size()
    dl = dl[dl.nfl_id.isin(nd[nd >= 100].index)]
    dl_m = dl.groupby("nfl_id").get_off.median().to_frame()
    dl_m["pressure_rate"] = dl[dl.pass_play].groupby("nfl_id").pressure.mean() * 100

    # OL pressure allowed rate (>= 100 pass-block snaps)
    ol = con.execute("""SELECT nfl_id, AVG(CASE WHEN pressure_allowed THEN 1.0 ELSE 0 END) * 100 AS pressure_allowed_rate,
                               COUNT(*) AS n FROM player_play WHERE pressure_allowed IS NOT NULL GROUP BY 1""").df()
    ol = ol[ol.n >= 100].set_index("nfl_id").pressure_allowed_rate

    snaps = con.execute("""SELECT nfl_id, season, COUNT(*) AS n FROM player_play GROUP BY 1, 2""").df() \
        .pivot(index="nfl_id", columns="season", values="n").add_prefix("reg_snaps_")

    out = (p.set_index("nfl_id").join(f).join(ga).join(game_top).join(sep_r).join(dl_m).join(ol).join(snaps))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    out.reset_index().to_parquet(CACHE)
    return out.reset_index()


def load_metrics(rebuild: bool = False) -> pd.DataFrame:
    if rebuild or not CACHE.exists():
        return build_metrics()
    return pd.read_parquet(CACHE)


def load_scouting() -> pd.DataFrame:
    """Scouting tags for every position tagged so far (WR, DB), with DB top_speed
    from the revised re-tag. Returns tag rows with nfl_id."""
    frames = []
    ext = scouting.EXTERNAL
    if (ext / "scout_tags_wr_pilot.csv").exists():
        wr = scouting.load_wr_tags()
        names = data.connect().execute("SELECT nfl_id, display_name FROM players").df()
        wr = wr.drop(columns="nfl_id", errors="ignore").merge(names, left_on="player", right_on="display_name", how="left")
        frames.append(wr)
    if (ext / "scout_tags_db.csv").exists():
        db = pd.read_csv(ext / "scout_tags_db.csv")
        if (ext / "scout_tags_db_speed_v2.csv").exists():
            v2 = pd.read_csv(ext / "scout_tags_db_speed_v2.csv")
            db = pd.concat([db[db.trait != "top_speed"], v2[v2.trait != "NONE"]], ignore_index=True)
        frames.append(db)
    if not frames:
        return pd.DataFrame(columns=["nfl_id", "trait", "polarity", "evidence", "source"])
    return pd.concat(frames, ignore_index=True)


def _pct(series: pd.Series, value, higher_is_better: bool) -> float:
    s = series.dropna()
    if pd.isna(value) or len(s) < 5:
        return np.nan
    pct = (s < value).mean() + 0.5 * (s == value).mean()
    return 100 * (pct if higher_is_better else 1 - pct)


def card(query: str, metrics: pd.DataFrame | None = None) -> str:
    m = metrics if metrics is not None else load_metrics()
    name, _, pos = query.partition("/")            # optional position filter: "Anthony Johnson/CB"
    hits = m[m.display_name.str.contains(name.strip(), case=False, regex=False)]
    if pos:
        hits = hits[hits.nfl_position.str.upper() == pos.strip().upper()]
    if hits.empty:
        return f"No player matching {query!r}."
    if len(hits) > 1:
        return "Several matches; be more specific:\n" + "\n".join(
            f"  {r.display_name} ({r.nfl_position}, {r.draft_year}, {r.college_name})" for r in hits.itertuples())
    r = hits.iloc[0]
    grp = m[m.group == r.group]
    pick = f"round {int(r.draft_round)}, pick {int(r.draft_overall_pick)}" if pd.notna(r.draft_overall_pick) else "undrafted"
    lines = [f"{r.display_name} · {r.nfl_position} · {r.college_name} · {int(r.draft_year)} draft, {pick}",
             f"{r.combine_height:.1f} in, {r.combine_weight:.0f} lb · NGS athleticism {r.ngs_athleticism_score}",
             "", f"{'Measure':58s} {'Value':>9s}   Rank within {r.group} (pct; higher = better)"]
    for col, (label, unit, hib) in METRICS.items():
        v = r.get(col)
        if pd.isna(v) or (col == "burst_tau" and r.group not in ("OL", "DL")):
            continue  # burst is only reliably measured for linemen (notebook 04)
        pct = _pct(grp[col], v, hib)
        bar = "" if np.isnan(pct) else "█" * int(round(pct / 10))
        lines.append(f"{label:58s} {v:7.2f} {unit:3s} {'' if np.isnan(pct) else f'{pct:3.0f}':>4s} {bar}")
    seasons = [c for c in m.columns if c.startswith("reg_snaps_")]
    snaps = ", ".join(f"{c[-4:]}: {int(r[c])}" for c in seasons if pd.notna(r[c]))
    lines += ["", f"Regular-season snaps: {snaps or 'none'} · career starts {r.career_games_started} · "
                  f"Pro Bowls {r.pro_bowl_original_ballot}"]

    tags = load_scouting()
    t = tags[tags.nfl_id == r.nfl_id]
    if t.empty:
        lines += ["", "Scouting tags: none (position not tagged yet)"]
    elif (t.trait == "NOT_FOUND").all():
        lines += ["", "Scouting tags: no Pro Football Network report found"]
    else:
        t = t[~t.trait.isin(["NONE", "NOT_FOUND"])]
        lines += ["", f"Scouting notes ({t.source.dropna().iloc[0] if t.source.notna().any() else 'PFN'}):"]
        for trait, g in t.groupby("trait", sort=False):
            notes = "; ".join(f"{'+' if x.polarity > 0 else '−' if x.polarity < 0 else '~'} {x.evidence}" for x in g.itertuples())
            lines.append(f"  {trait:16s} score {g.polarity.mean():+.2f}  {notes}")
    return "\n".join(lines)


if __name__ == "__main__":
    args = sys.argv[1:]
    rebuild = "--rebuild" in args
    names = [a for a in args if a != "--rebuild"]
    met = load_metrics(rebuild=rebuild)
    for q in names or []:
        print(card(q, met))
        print()
    if not names:
        print(f"Cached metrics for {len(met)} players at {CACHE}")

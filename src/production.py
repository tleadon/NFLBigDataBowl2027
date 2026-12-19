"""Amendment 7: do in-game traits and the 40 connect to receiving production?

Outcome: WR yards per route run (YPRR), regular season, >= 100 routes.
Traits are measured on untargeted routes only, so trait and yards come from
different plays (a catch-and-run raises both top speed and yards).
"""
import numpy as np
import pandas as pd

import analysis
import measures as ms

MIN_ROUTES = 100
MIN_UNTARGETED = 50
MIN_DEEP = 20


def yprr(con, min_routes: int = MIN_ROUTES) -> pd.DataFrame:
    """Per-WR yards per route run, plus a split-half (odd/even game_id) version for reliability."""
    r = con.execute("""SELECT pp.nfl_id, pp.game_id, COALESCE(pp.rec_yards, 0) AS rec_yards
                       FROM player_play pp JOIN players p USING (nfl_id)
                       WHERE p.nfl_position = 'WR' AND pp.route_ran IS NOT NULL""").df()
    g = r.groupby("nfl_id").agg(routes=("rec_yards", "size"), yards=("rec_yards", "sum"))
    g["yprr"] = g.yards / g.routes
    r["half"] = r.game_id % 2
    h = r.groupby(["nfl_id", "half"]).rec_yards.agg(["sum", "size"]).unstack("half")
    g["yprr_odd"] = h[("sum", 1)] / h[("size", 1)]
    g["yprr_even"] = h[("sum", 0)] / h[("size", 0)]
    return g[g.routes >= min_routes].reset_index()


def yprr_reliability(y: pd.DataFrame) -> float:
    """Spearman-Brown split-half reliability of YPRR (odd vs even games)."""
    d = y.dropna(subset=["yprr_odd", "yprr_even"])
    rh = d.yprr_odd.corr(d.yprr_even)
    return 2 * rh / (1 + rh)


def untargeted_speed(con, min_untargeted: int = MIN_UNTARGETED) -> pd.DataFrame:
    """Top third of per-route max speed on untargeted routes (all routes, and vertical routes), in mph."""
    pm = con.execute("""
        WITH routes AS (SELECT pp.game_id, pp.play_id, pp.nfl_id, pp.route_ran FROM player_play pp
                        JOIN players p USING (nfl_id)
                        WHERE p.nfl_position = 'WR' AND pp.route_ran IS NOT NULL AND NOT pp.target),
             snap AS (SELECT game_id, play_id, nfl_id, MIN(time) AS t_snap FROM game_tracking
                      WHERE event = 'ball_snap' GROUP BY 1, 2, 3)
        SELECT r.nfl_id, r.route_ran, MAX(gt.s) AS play_max
        FROM routes r JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = r.game_id AND gt.play_id = r.play_id AND gt.nfl_id = r.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY r.nfl_id, r.game_id, r.play_id, r.route_ran""").df()
    n = pm.groupby("nfl_id").size()
    a = pm[pm.nfl_id.isin(n[n >= min_untargeted].index)]
    out = a.groupby("nfl_id").play_max.agg(ms.top_third).mul(ms.MPH).rename("game_top_mph").to_frame()
    v = pm[pm.route_ran.isin(ms.VERTICAL_ROUTES)]
    nv = v.groupby("nfl_id").size()
    out["deep_top_mph"] = v[v.nfl_id.isin(nv[nv >= MIN_DEEP].index)].groupby("nfl_id").play_max.agg(ms.top_third).mul(ms.MPH)
    return out.reset_index()


def untargeted_separation(con) -> pd.DataFrame:
    """Player mean of the separation context residual (as separation_player_share) on untargeted routes."""
    import statsmodels.formula.api as smf
    sep = con.execute("""SELECT pp.nfl_id, pp.target, pp.separation_at_pass_forward AS sep, pp.route_ran,
                                pp.pass_length, pp.team_coverage_man_zone AS cov
                         FROM player_play pp JOIN players p USING (nfl_id)
                         WHERE p.nfl_position = 'WR' AND pp.separation_at_pass_forward IS NOT NULL
                           AND pp.route_ran IS NOT NULL AND pp.pass_length IS NOT NULL
                           AND pp.team_coverage_man_zone IS NOT NULL""").df()
    sep["resid"] = smf.ols("sep ~ C(route_ran) + pass_length + C(cov)", sep).fit().resid
    u = sep[~sep.target.astype(bool)]
    g = u.groupby("nfl_id").resid.agg(["mean", "size"])
    return g[g["size"] >= MIN_UNTARGETED]["mean"].rename("separation").reset_index()


def production_table(con) -> pd.DataFrame:
    y = yprr(con)
    d = (y.merge(untargeted_speed(con), on="nfl_id", how="left")
          .merge(untargeted_separation(con), on="nfl_id", how="left")
          .merge(ms.forty_top(con).assign(forty_top_mph=lambda f: f.forty_top * ms.MPH)[["nfl_id", "forty_top_mph"]],
                 on="nfl_id", how="left"))
    pick = con.execute("SELECT nfl_id, draft_overall_pick AS pick FROM players").df()
    d = d.merge(pick, on="nfl_id", how="left")
    d["udfa"] = d.pick.isna().astype(int)
    d["log_pick"] = np.log(d.pick.fillna(260))
    return d


def production_tests(con, d: pd.DataFrame | None = None) -> tuple[pd.DataFrame, dict]:
    d = production_table(con) if d is None else d
    specs = [("P1", "in-game top speed (untargeted routes) → YPRR", "game_top_mph"),
             ("P2", "separation (untargeted routes) → YPRR", "separation"),
             ("P3", "tracked 40 top speed → YPRR", "forty_top_mph"),
             ("P1 deep (exploratory)", "deep-route top speed (untargeted) → YPRR", "deep_top_mph")]
    rows = []
    for test, label, x in specs:
        s = d.dropna(subset=[x, "yprr"])
        row = analysis._row(test, label, s, x, "yprr")
        r2, lo2, hi2 = analysis.boot_ci(s, x, "yprr", ["log_pick", "udfa"])
        row.update(slope=round(float(np.polyfit(s[x], s.yprr, 1)[0]), 3),
                   r_draft=round(r2, 2), ci_low_draft=round(lo2, 2), ci_high_draft=round(hi2, 2))
        rows.append(row)
    t = pd.DataFrame(rows)
    info = {"wrs": len(d), "yprr_reliability": round(yprr_reliability(d), 2),
            "yprr_mean": round(d.yprr.mean(), 2), "yprr_sd": round(d.yprr.std(), 2)}
    return t, info


def holm_check(con, d: pd.DataFrame, tests: pd.DataFrame) -> pd.DataFrame:
    """Percentile CIs at the Holm levels for the passing primary tests (ordered by r, a proxy for p)."""
    prim = tests[tests.test.isin(["P1", "P2", "P3"])].sort_values("r", ascending=False)
    xs = {"P1": "game_top_mph", "P2": "separation", "P3": "forty_top_mph"}
    out = []
    for k, (_, row) in enumerate(prim.iterrows()):
        alpha = 0.05 / (3 - k)
        s = d.dropna(subset=[xs[row.test], "yprr"])
        rng = np.random.default_rng(analysis.SEED)
        idx = np.arange(len(s))
        vals = [analysis.partial_r(s.iloc[rng.choice(idx, len(idx))], xs[row.test], "yprr") for _ in range(analysis.N_BOOT)]
        lo = np.nanpercentile(vals, 100 * alpha / 2)
        out.append({"test": row.test, "holm_level": round(1 - alpha, 4), "ci_low_holm": round(lo, 2), "survives": lo > 0})
    return pd.DataFrame(out)


def route_mix(con) -> pd.DataFrame:
    """Per-WR share of vertical routes (GO/POST/CORNER/WHEEL), targets per route and yards per target."""
    return con.execute("""SELECT nfl_id, AVG((route_ran IN ('GO', 'POST', 'CORNER', 'WHEEL'))::INT) AS vert_share,
                                 AVG(target::INT) AS targets_per_route,
                                 SUM(COALESCE(rec_yards, 0)) / NULLIF(SUM(target::INT), 0) AS yards_per_target
                          FROM player_play pp JOIN players p USING (nfl_id)
                          WHERE p.nfl_position = 'WR' AND route_ran IS NOT NULL GROUP BY 1""").df()


def production_diagnostics(con, d: pd.DataFrame) -> pd.DataFrame:
    """Exploratory diagnostics for the failed P1. E1, E2 and E3 were fixed in HYPOTHESES.md before running;
    "E1 | route mix" and the rows marked with a dash were added while running them."""
    pm = con.execute("""
        WITH routes AS (SELECT pp.game_id, pp.play_id, pp.nfl_id FROM player_play pp JOIN players p USING (nfl_id)
                        WHERE p.nfl_position = 'WR' AND pp.route_ran IS NOT NULL),
             ev AS (SELECT game_id, play_id, nfl_id, MIN(CASE WHEN event = 'ball_snap' THEN time END) AS t0,
                           MIN(CASE WHEN event = 'pass_forward' THEN time END) AS t1 FROM game_tracking GROUP BY 1, 2, 3)
        SELECT r.nfl_id, MAX(gt.s) AS play_max FROM routes r JOIN ev USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = r.game_id AND gt.play_id = r.play_id AND gt.nfl_id = r.nfl_id
             AND gt.time >= ev.t0 AND gt.time <= ev.t1 AND gt.s <= 12
        WHERE ev.t1 IS NOT NULL GROUP BY r.nfl_id, r.game_id, r.play_id""").df()
    n = pm.groupby("nfl_id").size()
    e1 = (pm[pm.nfl_id.isin(n[n >= MIN_UNTARGETED].index)].groupby("nfl_id").play_max.agg(ms.top_third)
          .mul(ms.MPH).rename("prethrow_top_mph").reset_index())
    d = d.merge(e1, on="nfl_id", how="left").merge(route_mix(con), on="nfl_id", how="left")
    e = d.dropna(subset=["prethrow_top_mph"])
    row = analysis._row
    return pd.DataFrame([
        row("E1", "pre-throw top speed (all routes) → YPRR", e, "prethrow_top_mph", "yprr"),
        row("E1 | route mix", "pre-throw top speed → YPRR | vertical-route share", e, "prethrow_top_mph", "yprr", ["vert_share"]),
        row("E2", "untargeted top speed → YPRR | vertical-route share", d, "game_top_mph", "yprr", ["vert_share"]),
        row("E3", "untargeted top speed → YPRR | targets per route", d, "game_top_mph", "yprr", ["targets_per_route"]),
        row("—", "untargeted top speed → targets per route", d, "game_top_mph", "targets_per_route"),
        row("—", "untargeted top speed → yards per target", d, "game_top_mph", "yards_per_target"),
        row("—", "untargeted top speed ↔ vertical-route share", d, "game_top_mph", "vert_share"),
        row("—", "pre-throw ↔ untargeted top speed", e, "prethrow_top_mph", "game_top_mph"),
        row("—", "separation → targets per route", d, "separation", "targets_per_route"),
        row("—", "separation → yards per target", d, "separation", "yards_per_target"),
    ]).drop(columns="verdict")


def slot_share(con) -> pd.DataFrame:
    """Per-WR share of routes run from the slot (lined_up_position = SLOT_WR)."""
    return con.execute("""SELECT nfl_id, AVG((lined_up_position = 'SLOT_WR')::INT) AS slot_share
                          FROM player_play pp JOIN players p USING (nfl_id)
                          WHERE p.nfl_position = 'WR' AND route_ran IS NOT NULL GROUP BY 1""").df()


def reviewer_checks(con, d: pd.DataFrame) -> pd.DataFrame:
    """Amendment 7 reviewer checks R1-R3 (exploratory; fixed in HYPOTHESES.md before running)."""
    names = con.execute("SELECT nfl_id, display_name FROM players").df()
    d = d.merge(route_mix(con), on="nfl_id", how="left").merge(slot_share(con), on="nfl_id", how="left").merge(names, on="nfl_id")
    row = analysis._row
    ranked = d.assign(x=d.game_top_mph.rank(), y=d.yprr.rank())
    low = (yprr(con, 50).merge(untargeted_speed(con, 30), on="nfl_id"))
    out = pd.DataFrame([
        row("R1", "P1 without Puka Nacua", d[d.display_name != "Puka Nacua"], "game_top_mph", "yprr"),
        row("R1", "P1 as Spearman rank correlation", ranked, "x", "y"),
        row("R2", "P1 | slot share", d, "game_top_mph", "yprr", ["slot_share"]),
        row("R2", "P1 | slot share + vertical-route share", d, "game_top_mph", "yprr", ["slot_share", "vert_share"]),
        row("—", "untargeted top speed ↔ slot share", d, "game_top_mph", "slot_share"),
        row("—", "slot share ↔ yards per route", d, "slot_share", "yprr"),
        row("R3", "P1 at >= 50 routes (>= 30 untargeted)", low, "game_top_mph", "yprr"),
    ]).drop(columns="verdict")
    return out


def panel_checks(con, d: pd.DataFrame, rushers: pd.DataFrame) -> pd.DataFrame:
    """Second-panel checks C1-C2 (exploratory; fixed in HYPOTHESES.md before running)."""
    row = analysis._row
    w = d.merge(route_mix(con), on="nfl_id", how="left").dropna(subset=["forty_top_mph", "vert_share"])
    g = rushers.dropna(subset=["pressure_rate", "getoff_listed"]).copy()
    g["interior"] = g.pos.isin(["DT", "NT"]).astype(int)
    g["quick"] = -g.getoff_listed  # positive = quicker get-off
    b = np.linalg.lstsq(np.column_stack([np.ones(len(g)), g.quick, g.interior]), g.pressure_rate, rcond=None)[0]
    out = pd.DataFrame([
        row("C1", "tracked 40 top speed → vertical-route share (WR)", w, "forty_top_mph", "vert_share"),
        row("C1 | draft", "… | log draft slot, undrafted", w, "forty_top_mph", "vert_share", ["log_pick", "udfa"]),
        row("C2 raw", "quicker get-off → pressure rate (DL)", g, "quick", "pressure_rate"),
        row("C2", "quicker get-off → pressure rate | edge vs interior", g, "quick", "pressure_rate", ["interior"]),
    ]).drop(columns="verdict")
    out.attrs["pressure_pp_per_0.1s"] = round(float(b[1]) * 0.1 * 100, 2)
    out.attrs["pressure_mean_pct"] = round(float(g.pressure_rate.mean()) * 100, 2)
    out.attrs["getoff_sd_s"] = round(float(g.getoff_listed.std()), 3)
    return out

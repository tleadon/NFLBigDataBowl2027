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


def yprr(con) -> pd.DataFrame:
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
    return g[g.routes >= MIN_ROUTES].reset_index()


def yprr_reliability(y: pd.DataFrame) -> float:
    """Spearman-Brown split-half reliability of YPRR (odd vs even games)."""
    d = y.dropna(subset=["yprr_odd", "yprr_even"])
    rh = d.yprr_odd.corr(d.yprr_even)
    return 2 * rh / (1 + rh)


def untargeted_speed(con) -> pd.DataFrame:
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
    a = pm[pm.nfl_id.isin(n[n >= MIN_UNTARGETED].index)]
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

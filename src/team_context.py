"""Team-season context (HYPOTHESES.md Amendment 6, T1-T3).

A team-season bundles the coaching staff, quarterback and scheme for one year. Crossed random
effects (player + team-season) split an in-game measure's stable level into the part that
belongs to the player and the part that belongs to where he played; teammates and the few
players who changed teams make the split possible.
"""
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

import analysis
import measures as ms
import scouting

MIN_PLAYS = 30


def crossed_vc(d: pd.DataFrame, y: str) -> dict:
    """REML fit of y ~ 1 + (1 | nfl_id) + (1 | ts). Returns variances and team-season BLUPs."""
    d = d[[y, "nfl_id", "ts"]].reset_index(drop=True).assign(one=1)
    m = sm.MixedLM.from_formula(f"{y} ~ 1", groups="one", data=d,
                                vc_formula={"p": "0 + C(nfl_id)", "g": "0 + C(ts)"})
    r = m.fit(reml=True)
    v = dict(zip(m.exog_vc.names, r.vcomp))
    re_ = r.random_effects[1]
    blup = {re.search(r"C\(ts\)\[(?:T\.)?([^\]]*)\]", k).group(1): val for k, val in re_.items() if k.startswith("g[")}
    return {"var_player": v["p"], "var_team": v["g"], "var_resid": r.scale, "team_blup": pd.Series(blup)}


def _share(fit: dict) -> float:
    s = fit["var_player"] + fit["var_team"]
    return fit["var_team"] / s if s > 0 else np.nan


def _min_plays(d: pd.DataFrame) -> pd.DataFrame:
    n = d.groupby(["nfl_id", "ts"]).transform("size")
    return d[n >= MIN_PLAYS]


def _cells(d: pd.DataFrame, y: str):
    """Player-team-season cell means, counts, design indices, and the pooled within-cell variance."""
    g = d.groupby(["nfl_id", "ts"])[y]
    c = g.agg(["mean", "size"]).reset_index()
    ss_within = (g.transform(lambda v: v - v.mean()) ** 2).sum()
    s2e = ss_within / (len(d) - len(c))
    pi = pd.factorize(c.nfl_id)[0]
    ti = pd.factorize(c.ts)[0]
    return c["mean"].to_numpy(float), c["size"].to_numpy(float), pi, ti, s2e


def _reml_cells(ybar, n, pi, ti, s2e) -> tuple[float, float]:
    """REML for ybar_c = mu + u_p + v_t + e_c, Var(e_c) = s2e / n_c (s2e fixed). Returns (var_player, var_team)."""
    from scipy.optimize import minimize
    P = np.eye(pi.max() + 1)[pi]
    T = np.eye(ti.max() + 1)[ti]
    PP, TT, D = P @ P.T, T @ T.T, np.diag(s2e / n)
    one = np.ones(len(ybar))

    from scipy.linalg import cho_factor, cho_solve

    def nll(theta):
        vp, vt = np.exp(theta)
        V = vp * PP + vt * TT + D
        try:
            c = cho_factor(V, lower=True, check_finite=False)
        except np.linalg.LinAlgError:
            return 1e12
        Vi1, Viy = cho_solve(c, one, check_finite=False), cho_solve(c, ybar, check_finite=False)
        xtvx = one @ Vi1
        mu = (one @ Viy) / xtvx
        r = ybar - mu
        return 2 * np.log(np.diag(c[0])).sum() + np.log(xtvx) + r @ cho_solve(c, r, check_finite=False)

    lo_b, hi_b = np.log(1e-8 * s2e), np.log(10 * max(np.var(ybar), 1e-8))
    start = np.log(max(np.var(ybar), 1e-8) / 3)
    best = min((minimize(nll, x0, method="L-BFGS-B", bounds=[(lo_b, hi_b)] * 2)
                for x0 in ([start, start], [start, start - 3], [start - 3, start])), key=lambda r: r.fun)
    vp, vt = np.exp(best.x)
    floor = 1e-6 * s2e  # numerically zero
    return (vp if vp > floor else 0.0), (vt if vt > floor else 0.0)


def _param_boot_share(ybar, n, pi, ti, s2e, vp, vt, draws: int = 1000, seed: int = analysis.SEED):
    """Parametric bootstrap of the team share on the real design (Amendment 6 deviation)."""
    rng = np.random.default_rng(seed)
    npl, nts = pi.max() + 1, ti.max() + 1
    shares = []
    for _ in range(draws):
        yb = (rng.normal(0, np.sqrt(vp), npl)[pi] + rng.normal(0, np.sqrt(vt), nts)[ti]
              + rng.normal(0, np.sqrt(s2e / n)))
        bp, bt = _reml_cells(yb, n, pi, ti, s2e)
        shares.append(bt / (bp + bt) if bp + bt > 0 else np.nan)
    shares = np.array(shares)
    lo, hi = np.nanpercentile(shares, [2.5, 97.5])
    return lo, hi, int(np.isnan(shares).sum())


def separation_routes(con) -> pd.DataFrame:
    """Per-route separation context residuals (as in analysis.separation_player_share), with team-season."""
    sep = con.execute("""SELECT pp.nfl_id, pp.team_abbr, pp.season, pp.separation_at_pass_forward AS sep,
                                pp.route_ran, pp.pass_length, pp.team_coverage_man_zone AS cov
                         FROM player_play pp JOIN players p USING (nfl_id)
                         WHERE p.nfl_position = 'WR' AND pp.separation_at_pass_forward IS NOT NULL
                           AND pp.route_ran IS NOT NULL AND pp.pass_length IS NOT NULL
                           AND pp.team_coverage_man_zone IS NOT NULL""").df()
    sep["resid"] = smf.ols("sep ~ C(route_ran) + pass_length + C(cov)", sep).fit().resid
    sep["ts"] = sep.team_abbr + "_" + sep.season.astype(str)
    return sep


def getoff_snaps(con) -> pd.DataFrame:
    """Per-snap alignment-adjusted get-off (as in analysis.rusher_table), with team-season."""
    sn = con.execute("""SELECT pp.nfl_id, pp.team_abbr, pp.season, pp.lined_up_position AS align, pp.player_get_off AS get_off
                        FROM player_play pp JOIN players p USING (nfl_id)
                        WHERE p.nfl_position IN ('DE', 'DT', 'NT', 'OLB') AND pp.player_get_off IS NOT NULL""").df()
    sn["adj_align"] = sn.get_off - sn.groupby("align").get_off.transform("median")
    sn["ts"] = sn.team_abbr + "_" + sn.season.astype(str)
    return sn


def decompose(d: pd.DataFrame, y: str, boot: bool = True) -> dict:
    """T1/T2: team share of the stable level, its cluster-bootstrap CI, and reliability without the team part."""
    d = _min_plays(d)
    fit = crossed_vc(d, y)
    kbar = d.groupby("nfl_id").size().mean()
    vp, vt, ve = fit["var_player"], fit["var_team"], fit["var_resid"]
    out = {"players": d.nfl_id.nunique(), "team_seasons": d.ts.nunique(), "plays": len(d),
           "var_player": vp, "var_team": vt, "var_resid": ve, "team_share": _share(fit),
           "player_icc_per_play": vp / (vp + vt + ve), "mean_plays_per_player": round(kbar),
           "reliability_player_only": (kbar * vp) / (kbar * vp + ve) if vp > 0 else 0.0}
    ybar, n, pi, ti, s2e = _cells(d, y)
    cp, ct = _reml_cells(ybar, n, pi, ti, s2e)
    out["team_share_cells"] = ct / (cp + ct) if cp + ct > 0 else np.nan
    if boot:
        out["ci_low"], out["ci_high"], out["failed_draws"] = _param_boot_share(ybar, n, pi, ti, s2e, cp, ct)
    return out, fit


def _team_context(plays: pd.DataFrame, fit: dict) -> pd.DataFrame:
    """A player's team context: mean team-season BLUP over his plays."""
    return (plays.assign(tc=plays.ts.map(fit["team_blup"]).fillna(0.0))
            .groupby("nfl_id").tc.mean().rename("team_ctx").reset_index())


def _deep_plays(con) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-play top speed with team-season: WR vertical routes and DB deep coverage (same filters as measures.py)."""
    snap = "SELECT game_id, play_id, nfl_id, MIN(time) AS t_snap FROM game_tracking WHERE event = 'ball_snap' GROUP BY 1, 2, 3"
    routes = "', '".join(ms.VERTICAL_ROUTES)
    wr = con.execute(f"""
        WITH r AS (SELECT pp.game_id, pp.play_id, pp.nfl_id, pp.team_abbr, pp.season FROM player_play pp
                   JOIN players p USING (nfl_id) WHERE p.nfl_position = 'WR' AND pp.route_ran IN ('{routes}')),
             snap AS ({snap})
        SELECT r.nfl_id, r.team_abbr, r.season, MAX(gt.s) AS play_max FROM r JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = r.game_id AND gt.play_id = r.play_id AND gt.nfl_id = r.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY r.nfl_id, r.game_id, r.play_id, r.team_abbr, r.season""").df()
    db = con.execute(f"""
        WITH c AS (SELECT pp.game_id, pp.play_id, pp.nfl_id, pp.team_abbr, pp.season FROM player_play pp
                   JOIN players p USING (nfl_id) WHERE p.nfl_position IN ('CB', 'SS', 'FS', 'DB')
                   AND pp.coverage_assignment IS NOT NULL AND pp.pass_length >= 15),
             snap AS ({snap})
        SELECT c.nfl_id, c.team_abbr, c.season, MAX(gt.s) AS play_max FROM c JOIN snap USING (game_id, play_id, nfl_id)
        JOIN game_tracking gt ON gt.game_id = c.game_id AND gt.play_id = c.play_id AND gt.nfl_id = c.nfl_id
             AND gt.time >= snap.t_snap AND gt.s <= 12
        GROUP BY c.nfl_id, c.game_id, c.play_id, c.team_abbr, c.season""").df()
    for d in (wr, db):
        d["ts"] = d.team_abbr + "_" + d.season.astype(str)
    return wr, db


def scouting_with_team(con, tags: pd.DataFrame, rushers: pd.DataFrame, sep_fit: dict, go_fit: dict,
                       sep: pd.DataFrame, sn: pd.DataFrame) -> pd.DataFrame:
    """T3: original tests re-run with team context as an extra control."""
    rows = []
    # scout speed -> deep speed | 40 (+ team context)
    wr_p, db_p = _deep_plays(con)
    sc = scouting.trait_scores(tags[tags.group.isin(["WR", "DB"])], key="nfl_id")[["nfl_id", "top_speed"]] \
        .rename(columns={"top_speed": "scout_speed"}).dropna()
    f = ms.forty_top(con)
    wr = ms.wr_game_speed(con).merge(f, on="nfl_id").merge(sc, on="nfl_id")
    wr = wr[wr.nfl_id.isin(tags[tags.group == "WR"].nfl_id)].dropna(subset=["deep_top"])
    wr = wr.merge(_team_context(wr_p, crossed_vc(wr_p, "play_max")), on="nfl_id")
    pos = con.execute("SELECT nfl_id, nfl_position FROM players").df()
    db = ms.db_game_speed(con).merge(f, on="nfl_id").merge(sc, on="nfl_id").merge(pos, on="nfl_id")
    db = db[db.nfl_position.isin(["CB", "SS", "FS", "DB"])]
    db = db.merge(_team_context(db_p, crossed_vc(db_p, "play_max")), on="nfl_id")
    for test, d in [("WR deep", wr), ("V1", db)]:
        r0 = analysis.partial_r(d, "scout_speed", "deep_top", ["forty_top"])
        rows.append({**analysis._row(test + " + team", "scout speed ↔ deep speed | 40, team context", d,
                                      "scout_speed", "deep_top", ["forty_top", "team_ctx"]), "r_original": round(r0, 2)})
    a, b = rows[0], rows[1]
    r, lo, hi, p, q = analysis.fisher_pool([(a["r"], a["n"]), (b["r"], b["n"])], k_controls=2)
    rows.append({"test": "pooled + team", "relationship": "WR deep + DB pooled, team context", "n": a["n"] + b["n"],
                 "r": round(r, 2), "ci_low": round(lo, 2), "ci_high": round(hi, 2), "verdict": "", "r_original": 0.26})

    # K3: scout agility -> separation | weight, 40 (+ team context)
    sct = scouting.trait_scores(tags[tags.group == "WR"], key="nfl_id")
    n = sep.groupby("nfl_id").size()
    sp = sep[sep.nfl_id.isin(n[n >= 50].index)].groupby("nfl_id").resid.mean().rename("sep_resid").reset_index()
    cr = con.execute("""SELECT p.nfl_id, cr.combine_weight AS weight FROM players p JOIN combine_results cr USING (nfl_id)""").df()
    k3 = (sct.merge(sp, on="nfl_id").merge(f, on="nfl_id").merge(cr, on="nfl_id")
          .merge(_team_context(sep, sep_fit), on="nfl_id")
          .dropna(subset=["scout_agility", "sep_resid", "weight", "forty_top"]))
    r0 = analysis.partial_r(k3, "scout_agility", "sep_resid", ["weight", "forty_top"])
    rows.append({**analysis._row("K3 + team", "scout agility ↔ separation | weight, 40, team context", k3,
                                 "scout_agility", "sep_resid", ["weight", "forty_top", "team_ctx"]), "r_original": round(r0, 2)})

    # G1 and D0 (robustness version) with team context
    g = rushers.merge(_team_context(sn, go_fit), on="nfl_id", how="left")
    scg = scouting.trait_scores(tags[tags.group == "DL"], key="nfl_id")[["nfl_id", "get_off"]].rename(columns={"get_off": "scout_getoff"})
    g1 = scg.merge(g, on="nfl_id").dropna(subset=["scout_getoff", "getoff_align", "team_ctx"])
    r0 = analysis.partial_r(g1, "scout_getoff", "getoff_align")
    rows.append({**analysis._row("G1 + team", "scout get-off ↔ get-off | team context", g1, "scout_getoff", "getoff_align",
                                 ["team_ctx"], hypothesis_sign=-1), "r_original": round(r0, 2)})
    d0 = g.dropna(subset=["tau", "ten_yd_split", "weight", "team_ctx"])
    r0 = analysis.partial_r(d0, "ten_yd_split", "getoff_align")
    rows.append({**analysis._row("D0 rob. + team", "10-yd split ↔ get-off (alignment adj.) | team context", d0,
                                 "ten_yd_split", "getoff_align", ["team_ctx"]), "r_original": round(r0, 2)})
    t = pd.DataFrame(rows)
    t["change"] = (t.r - t.r_original).round(2)
    return t

"""Every pre-registered test behind the writeup, as functions returning tables.
Definitions match HYPOTHESES.md and notebooks 02-07 (via src/measures.py);
statistics use fast numpy partial correlations so the public notebook runs in
minutes. Point estimates match the notebooks exactly; bootstrap intervals can
differ in the second decimal (different random draws).
"""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import betaln

import data
import kinematics as km
import measures as ms
import scouting

N_BOOT = 5000
SEED = 2027


# ---------- statistics ----------

def _resid(y: np.ndarray, Z: np.ndarray) -> np.ndarray:
    X = np.column_stack([np.ones(len(y)), Z]) if Z.size else np.ones((len(y), 1))
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ beta


def partial_r(df: pd.DataFrame, x: str, y: str, controls: list[str] = ()) -> float:
    Z = df[list(controls)].to_numpy(float) if controls else np.empty((len(df), 0))
    return float(np.corrcoef(_resid(df[x].to_numpy(float), Z), _resid(df[y].to_numpy(float), Z))[0, 1])


def boot_ci(df: pd.DataFrame, x: str, y: str, controls: list[str] = (), n: int = N_BOOT, seed: int = SEED):
    """Partial r with a players-resampled percentile bootstrap 95% CI."""
    rng = np.random.default_rng(seed)
    idx = np.arange(len(df))
    vals = [partial_r(df.iloc[rng.choice(idx, len(idx))], x, y, controls) for _ in range(n)]
    return partial_r(df, x, y, controls), *np.nanpercentile(vals, [2.5, 97.5])


def fisher_pool(rows: list[tuple[float, int]], k_controls: int = 1):
    """Fixed-effect pooling of (r, n) pairs via Fisher z; returns r, lo, hi, p, Q."""
    from scipy import stats
    z = np.array([np.arctanh(r) for r, _ in rows])
    w = np.array([n - 3 - k_controls for _, n in rows], float)
    zp, se = np.average(z, weights=w), 1 / np.sqrt(w.sum())
    q = float((w * (z - zp) ** 2).sum())
    return np.tanh(zp), np.tanh(zp - 1.96 * se), np.tanh(zp + 1.96 * se), 2 * (1 - stats.norm.cdf(abs(zp / se))), q


def _row(test, label, df, x, y, controls=(), hypothesis_sign=+1):
    r, lo, hi = boot_ci(df, x, y, list(controls))
    passed = (lo > 0) if hypothesis_sign > 0 else (hi < 0)
    return {"test": test, "relationship": label, "n": len(df), "r": round(r, 2), "ci_low": round(lo, 2),
            "ci_high": round(hi, 2), "verdict": "pass" if passed else "fail"}


# ---------- 1. reliability (notebook 02) ----------

def reliability_scan(con) -> pd.DataFrame:
    """Repeat reliability of tracked measures within drill and Combine year."""
    reps = con.execute("""WITH r AS (SELECT drill_type, drill_name, nfl_id, COUNT(DISTINCT event_id) AS n
                                     FROM combine_tracking GROUP BY 1, 2, 3)
                          SELECT drill_type, drill_name FROM r GROUP BY 1, 2
                          HAVING SUM(CASE WHEN n >= 2 THEN 1 ELSE 0 END) >= 25""").df()
    pairs = ",".join(f"('{a}', '{b}')" for a, b in reps.itertuples(index=False))
    frames = con.execute(f"""SELECT event_id, nfl_id, draft_year, drill_type, drill_name, time, x, y FROM combine_tracking
                             WHERE (drill_type, drill_name) IN ({pairs}) ORDER BY event_id, time""").df()

    def label(dt, dn):
        name = dn.replace("_DRILL", "").replace("_", " ").lower()
        name = {"forty yard dash": "40-yard dash", "back pedal and transition 45 degree reaction": "backpedal & transition 45°",
                "three cone": "3-cone"}.get(name, name)
        pos = dt.replace("SKILL_DRILLS_", "")
        return name if pos in ("FORTY_YARD_DASH", "THREE_CONE_DRILL", "SHORT_SHUTTLE") else f"{pos} {name}"

    feat = []
    for _, g in frames.groupby("event_id"):
        if len(g) < 9:
            continue
        k = km.smooth_track(g.x.to_numpy(), g.y.to_numpy())
        sp, at = k["speed"], k["a_tan"]
        on = int(np.argmax(sp > 0.5))
        feat.append({"nfl_id": g.nfl_id.iloc[0], "year": g.draft_year.iloc[0], "t0": g.time.iloc[0],
                     "drill": label(g.drill_type.iloc[0], g.drill_name.iloc[0]),
                     "Top speed": sp.max(), "Peak acceleration": at.max(), "Peak braking": -at.min(),
                     "Time to 90% speed": (np.argmax(sp >= 0.9 * sp.max()) - on) * 0.1,
                     "Speed after 1 s": sp[min(len(sp) - 1, on + 10)]})
    feat = pd.DataFrame(feat)
    M = ["Top speed", "Peak acceleration", "Peak braking", "Time to 90% speed", "Speed after 1 s"]
    z = feat.copy()
    z[M] = feat.groupby(["drill", "year"])[M].transform(lambda c: (c - c.mean()) / c.std())
    z = z.sort_values("t0")
    z = z[z.groupby(["drill", "nfl_id"]).t0.transform("size") >= 2]
    a = z.groupby(["drill", "nfl_id"]).nth(0).set_index(["drill", "nfl_id"])
    b = z.groupby(["drill", "nfl_id"]).nth(1).set_index(["drill", "nfl_id"])
    scan = pd.DataFrame({m: a[m].groupby("drill").corr(b[m]) for m in M})
    scan.insert(0, "n", a.groupby("drill").size())
    return scan.sort_values("Top speed", ascending=False)


def forty_validity(con) -> dict:
    """Tracked 40 top speed vs official 40 and run-to-run repeatability."""
    f = con.execute("""SELECT ct.event_id, ct.nfl_id, MIN(ct.time) AS t0, MAX(ct.s) AS top, ANY_VALUE(cr.forty) AS forty
                       FROM combine_tracking ct JOIN combine_results cr USING (nfl_id)
                       WHERE ct.drill_type = 'FORTY_YARD_DASH' GROUP BY 1, 2""").df()
    best = f.groupby("nfl_id").agg(top=("top", "max"), forty=("forty", "first")).dropna()
    reps = f.sort_values("t0").groupby("nfl_id").head(2)
    reps = reps[reps.groupby("nfl_id").event_id.transform("size") == 2]
    pr = reps.groupby("nfl_id").top.agg(["first", "last"])
    return {"r_tracked_vs_official": round(best.top.corr(best.forty), 3), "n": len(best),
            "r_run1_vs_run2": round(pr["first"].corr(pr["last"]), 3), "n_repeat": len(pr)}


def within_position_split_sd(con) -> pd.DataFrame:
    return con.execute("""SELECT combine_position, ROUND(STDDEV(ten_yd_split), 3) AS sd_10yd_split_s,
                                 ROUND(STDDEV(forty), 3) AS sd_forty_s
                          FROM combine_results GROUP BY 1 ORDER BY 1""").df()


# ---------- 2. speed translation (notebook 03) ----------

def speed_translation(con) -> pd.DataFrame:
    both = ms.forty_top(con).merge(ms.gauntlet_top(con), on="nfl_id")
    d = ms.wr_game_speed(con).merge(both, on="nfl_id")
    return pd.DataFrame([
        _row("S0", "tracked 40 top speed → in-game top speed (WR)", d, "forty_top", "game_top"),
        _row("—", "gauntlet top speed → in-game top speed (raw)", d, "gauntlet_top", "game_top"),
        _row("S1", "gauntlet → in-game top speed | 40", d, "gauntlet_top", "game_top", ["forty_top"]),
        {"test": "—", "relationship": "gauntlet vs 40 top speed (all WRs with both drills)", "n": len(both),
         "r": round(both.gauntlet_top.corr(both.forty_top), 2), "ci_low": np.nan, "ci_high": np.nan, "verdict": ""},
    ])


def separation_player_share(con) -> dict:
    """How much of per-route separation belongs to the receiver after context (route, pass length,
    coverage), by a one-way random-effects ANOVA estimator on context residuals (stable where the
    mixed model hits a zero-variance boundary), plus the reliability of a player's average."""
    import statsmodels.formula.api as smf
    sep = con.execute("""SELECT pp.nfl_id, pp.separation_at_pass_forward AS sep, pp.route_ran, pp.pass_length,
                                pp.team_coverage_man_zone AS cov
                         FROM player_play pp JOIN players p USING (nfl_id)
                         WHERE p.nfl_position = 'WR' AND pp.separation_at_pass_forward IS NOT NULL
                           AND pp.route_ran IS NOT NULL AND pp.pass_length IS NOT NULL
                           AND pp.team_coverage_man_zone IS NOT NULL""").df()
    sep["resid"] = smf.ols("sep ~ C(route_ran) + pass_length + C(cov)", sep).fit().resid
    n = sep.groupby("nfl_id").size()
    d = sep[sep.nfl_id.isin(n[n >= 50].index)]
    g = d.groupby("nfl_id").resid
    k, N = g.size(), len(d)
    J = len(k)
    msb = (k * (g.mean() - d.resid.mean()) ** 2).sum() / (J - 1)
    msw = ((d.resid - g.transform("mean")) ** 2).sum() / (N - J)
    n0 = (N - (k ** 2).sum() / N) / (J - 1)
    vb = max(0.0, (msb - msw) / n0)
    icc = vb / (vb + msw)
    kbar = N / J
    return {"players": J, "routes": N, "icc_per_route": round(icc, 4),
            "reliability_of_player_mean": round(kbar * icc / (1 + (kbar - 1) * icc), 2), "mean_routes": round(kbar)}


# ---------- 3. pass rush (notebook 04) ----------

def rusher_table(con) -> pd.DataFrame:
    """Per-rusher get-off (listed-position and per-snap alignment adjusted), shrunk pressure rate,
    burst tau, official 10-yd split, weight, draft slot. >= 100 snaps with get-off."""
    snaps = con.execute("""
        SELECT pp.nfl_id, p.nfl_position AS pos, pp.lined_up_position AS align, pp.player_get_off AS get_off,
               pp.pass_result IS NOT NULL AS pass_play,
               (pp.time_to_pressure IS NOT NULL OR pp.time_to_qb_hurry IS NOT NULL OR pp.sack > 0) AS pressure
        FROM player_play pp JOIN players p USING (nfl_id)
        WHERE p.nfl_position IN ('DE', 'DT', 'NT', 'OLB') AND pp.player_get_off IS NOT NULL""").df()
    snaps["adj_align"] = snaps.get_off - snaps.groupby("align").get_off.transform("median")
    n = snaps.groupby("nfl_id").size()
    q = snaps[snaps.nfl_id.isin(n[n >= 100].index)]
    g = q.groupby("nfl_id").agg(pos=("pos", "first"), get_off=("get_off", "median"), getoff_align=("adj_align", "median")).reset_index()
    g["getoff_listed"] = g.get_off - g.groupby("pos").get_off.transform("median")
    pr = q[q.pass_play].groupby("nfl_id").agg(k=("pressure", "sum"), n=("pressure", "size"))

    def nll(p):
        a, b = np.exp(p)
        return -np.sum(betaln(pr.k + a, pr.n - pr.k + b) - betaln(a, b))
    a, b = np.exp(minimize(nll, x0=[np.log(2), np.log(18)], method="Nelder-Mead").x)
    pr["pressure_rate"] = (pr.k + a) / (pr.n + a + b)
    g = g.merge(pr[["pressure_rate"]], left_on="nfl_id", right_index=True, how="left")

    reps = con.execute("""SELECT event_id, nfl_id, time, s FROM combine_tracking
                          WHERE drill_type = 'FORTY_YARD_DASH' ORDER BY event_id, time""").df()
    taus = []
    for _, r in reps.groupby("event_id"):
        b_ = km.fit_burst(r.s.to_numpy())
        if b_:
            taus.append({"nfl_id": r.nfl_id.iloc[0], "tau": b_["tau"]})
    g = g.merge(pd.DataFrame(taus).groupby("nfl_id").tau.mean().reset_index(), on="nfl_id", how="left")
    cr = con.execute("""SELECT p.nfl_id, cr.ten_yd_split, cr.combine_weight AS weight, p.draft_overall_pick AS pick
                        FROM players p JOIN combine_results cr USING (nfl_id)""").df()
    g = g.merge(cr, on="nfl_id", how="left")
    g["udfa"] = g.pick.isna().astype(int)
    g["log_pick"] = np.log(g.pick.fillna(260))
    return g


def pass_rush(con, g: pd.DataFrame | None = None) -> pd.DataFrame:
    g = rusher_table(con) if g is None else g
    full = g.dropna(subset=["tau", "ten_yd_split", "weight"])
    return pd.DataFrame([
        _row("D0", "official 10-yd split ↔ get-off (listed-position adj.)", full, "ten_yd_split", "getoff_listed"),
        _row("D0 robustness", "official 10-yd split ↔ get-off (alignment adj.)", full, "ten_yd_split", "getoff_align"),
        _row("D1", "burst τ ↔ get-off | 10-yd split, weight", full, "tau", "getoff_listed", ["ten_yd_split", "weight"]),
        _row("D2", "burst τ ↔ pressure | pick, UDFA, weight, 10-yd split", full, "tau", "pressure_rate",
             ["log_pick", "udfa", "weight", "ten_yd_split"], hypothesis_sign=-1),
        _row("exploratory", "in-game get-off ↔ pressure rate", g.dropna(subset=["pressure_rate"]), "getoff_listed",
             "pressure_rate", hypothesis_sign=-1),
    ])


# ---------- 4. scouts vs sensors (notebooks 05-07) ----------

def scouts_speed(con, tags: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """K1, K2 (WR, all routes), WR deep-route follow-up, V1 (DB), pooled WR+DB. Returns (tests, pooled)."""
    sc = scouting.trait_scores(tags[tags.group.isin(["WR", "DB"])], key="nfl_id")[["nfl_id", "top_speed"]] \
        .rename(columns={"top_speed": "scout_speed"}).dropna()
    f = ms.forty_top(con)
    wr = ms.wr_game_speed(con).merge(f, on="nfl_id").merge(sc, on="nfl_id")
    wr = wr[wr.nfl_id.isin(tags[tags.group == "WR"].nfl_id)]
    pos = con.execute("SELECT nfl_id, nfl_position FROM players").df()
    db = ms.db_game_speed(con).merge(f, on="nfl_id").merge(sc, on="nfl_id").merge(pos, on="nfl_id")
    db = db[db.nfl_position.isin(["CB", "SS", "FS", "DB"])]
    k1 = sc.merge(f, on="nfl_id")
    k1 = k1[k1.nfl_id.isin(tags[tags.group == "WR"].nfl_id)]
    rows = [
        _row("K1", "scout speed ↔ tracked 40 top speed (WR)", k1, "scout_speed", "forty_top"),
        _row("K2", "scout speed ↔ in-game top speed | 40 (WR, all routes)", wr.dropna(subset=["game_top"]),
             "scout_speed", "game_top", ["forty_top"]),
        _row("WR deep", "scout speed ↔ deep-route top speed | 40 (WR; exploratory)", wr.dropna(subset=["deep_top"]),
             "scout_speed", "deep_top", ["forty_top"]),
        _row("V1", "scout speed ↔ deep-coverage top speed | 40 (DB; pre-registered)", db, "scout_speed", "deep_top", ["forty_top"]),
    ]
    tests = pd.DataFrame(rows)
    wr_d, db_d = tests.set_index("test").loc["WR deep"], tests.set_index("test").loc["V1"]
    r, lo, hi, p, q = fisher_pool([(wr_d.r, int(wr_d.n)), (db_d.r, int(db_d.n))])
    pooled = pd.DataFrame([{"group": "WR + DB pooled", "n": int(wr_d.n + db_d.n), "r": round(r, 2),
                            "ci_low": round(lo, 2), "ci_high": round(hi, 2), "p": round(p, 3), "Q": round(q, 2)}])
    return tests, pooled


def scouts_separation(con, tags: pd.DataFrame) -> pd.DataFrame:
    """K3/K3b: scout agility → player-level separation residual (WR)."""
    import statsmodels.formula.api as smf
    sc = scouting.trait_scores(tags[tags.group == "WR"], key="nfl_id")
    sep = con.execute("""SELECT pp.nfl_id, pp.separation_at_pass_forward AS sep, pp.route_ran, pp.pass_length,
                                pp.team_coverage_man_zone AS cov
                         FROM player_play pp JOIN players p USING (nfl_id)
                         WHERE p.nfl_position = 'WR' AND pp.separation_at_pass_forward IS NOT NULL
                           AND pp.route_ran IS NOT NULL AND pp.pass_length IS NOT NULL
                           AND pp.team_coverage_man_zone IS NOT NULL""").df()
    sep["resid"] = smf.ols("sep ~ C(route_ran) + pass_length + C(cov)", sep).fit().resid
    n = sep.groupby("nfl_id").size()
    sp = sep[sep.nfl_id.isin(n[n >= 50].index)].groupby("nfl_id").resid.mean().rename("sep_resid").reset_index()
    cr = con.execute("""SELECT p.nfl_id, cr.combine_weight AS weight, p.draft_overall_pick AS pick
                        FROM players p JOIN combine_results cr USING (nfl_id)""").df()
    d = sc.merge(sp, on="nfl_id").merge(ms.forty_top(con), on="nfl_id").merge(cr, on="nfl_id")
    d["udfa"] = d.pick.isna().astype(int)
    d["log_pick"] = np.log(d.pick.fillna(260))
    t = d.dropna(subset=["scout_agility", "sep_resid", "weight", "forty_top"])
    return pd.DataFrame([
        _row("K3", "scout agility ↔ separation | weight, 40", t, "scout_agility", "sep_resid", ["weight", "forty_top"]),
        _row("K3b", "… | weight, 40, draft slot", t, "scout_agility", "sep_resid", ["weight", "forty_top", "log_pick", "udfa"]),
    ])


def scouts_getoff(con, tags: pd.DataFrame, g: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.Series]:
    """G1-G3 (DL). Returns (tests, distribution of scout get-off scores)."""
    g = rusher_table(con) if g is None else g
    sc = scouting.trait_scores(tags[tags.group == "DL"], key="nfl_id")
    dist = sc.get_off.dropna().round(2).value_counts().sort_index()
    d = sc[["nfl_id", "get_off"]].rename(columns={"get_off": "scout_getoff"}).merge(g, on="nfl_id")
    t1 = d.dropna(subset=["scout_getoff", "getoff_align"])
    t2 = d.dropna(subset=["scout_getoff", "getoff_align", "ten_yd_split", "weight"])
    t3 = d.dropna(subset=["scout_getoff", "pressure_rate", "log_pick", "weight", "ten_yd_split"])
    return pd.DataFrame([
        _row("G1", "scout get-off ↔ in-game get-off (alignment adj.)", t1, "scout_getoff", "getoff_align", hypothesis_sign=-1),
        _row("G2", "… | 10-yd split, weight", t2, "scout_getoff", "getoff_align", ["ten_yd_split", "weight"], hypothesis_sign=-1),
        _row("G3", "scout get-off ↔ pressure | pick, UDFA, weight, 10-yd split", t3, "scout_getoff", "pressure_rate",
             ["log_pick", "udfa", "weight", "ten_yd_split"]),
    ]), dist

"""Writeup figures. Run: python src/figures.py [fig2 fig3 fig4 fig5]
Saves PNGs to outputs/figures/writeup/. All numbers are computed with
src/measures.py, the same definitions as the pre-registered notebooks.
"""
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data  # noqa: E402
import kinematics as km  # noqa: E402
import measures as ms  # noqa: E402

warnings.filterwarnings("ignore")
OUT = Path(__import__("os").environ.get("BDB_FIG_DIR", data.ROOT / "outputs" / "figures" / "writeup"))

# Validated categorical palette (slots 1-2, light mode) + text/grid tokens
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans", "font.size": 11.5, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 0,
    "ytick.major.size": 0, "axes.axisbelow": True,
})


def _headline(fig, title, subtitle):
    fig.text(0.012, 0.975, title, fontsize=14.5, weight="bold", color=INK, va="top")
    fig.text(0.012, 0.915, subtitle, fontsize=11, color=INK2, va="top")


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(path)


def _partial(df, x, y, z):
    rx = smf.ols(f"{x} ~ {z}", df).fit().resid
    ry = smf.ols(f"{y} ~ {z}", df).fit().resid
    return np.corrcoef(rx, ry)[0, 1]


def _label(ax, x, y, text, dx=6, dy=6, ha="left"):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=10, color=INK, ha=ha,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, shrinkA=0, shrinkB=4))


def fig2_speed(con):
    """40 top speed vs gauntlet top speed as predictors of in-game top speed (WR)."""
    names = con.execute("SELECT nfl_id, display_name FROM players").df()
    d = (ms.wr_game_speed(con).merge(ms.forty_top(con), on="nfl_id").merge(ms.gauntlet_top(con), on="nfl_id")
         .merge(names, on="nfl_id"))
    import analysis
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.2), sharey=True)
    fig.subplots_adjust(top=0.72, wspace=0.08)
    for ax, col, title in [(axes[0], "forty_top", "Tracked 40-yard dash top speed"),
                           (axes[1], "gauntlet_top", "Gauntlet top speed (while catching)")]:
        x, y = d[col] * ms.MPH, d.game_top * ms.MPH
        r, lo, hi = analysis.boot_ci(d, col, "game_top")
        ax.scatter(x, y, s=42, color=BLUE, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        fit = smf.ols("y ~ x", pd.DataFrame({"x": x, "y": y})).fit()
        xs = pd.DataFrame({"x": np.linspace(x.min(), x.max(), 50)})
        band = fit.get_prediction(xs).summary_frame(alpha=0.05)
        ax.fill_between(xs.x, band.mean_ci_lower, band.mean_ci_upper, color=BLUE, alpha=0.15, lw=0, zorder=1)
        ax.plot(xs.x, band["mean"], color=BLUE, lw=2, zorder=2)
        ax.set_title(title + "\n" + f"r = {r:.2f} [{lo:.2f}, {hi:.2f}]".replace("-", "−"), loc="left", fontsize=11.5, color=INK)
        ax.set_xlabel("Combine (mph)")
        p = d[d.display_name == "Puka Nacua"]
        if len(p):
            _label(ax, float(p[col].iloc[0] * ms.MPH), float(p.game_top.iloc[0] * ms.MPH), "Puka Nacua", dx=-8, dy=-14, ha="right")
    axes[0].set_ylabel("In-game top speed (mph)")
    _headline(fig, "Sprint speed carries into NFL games. Gauntlet speed doesn't.",
              f"Wide receivers, 2023–25 draft classes (n = {len(d)}). In-game top speed: mean of each player's fastest third\n"
              "of routes. Shaded: 95% confidence band for the fitted line.")
    _save(fig, "fig2_speed_translation")


def fig3_forest(tests=None, pooled=None):
    """Scout speed judgment -> game speed beyond the 40 (notebooks 05-06), every estimate with its
    pre-registration status. `tests` / `pooled` are analysis.scouts_speed() outputs (bootstrap CIs for the
    single groups, Fisher-z for the pooled row); by default they're read from kaggle/scouting_results.json."""
    if tests is None:
        import json
        saved = json.loads((data.ROOT / "kaggle" / "scouting_results.json").read_text(encoding="utf-8"))
        tests, pooled = pd.DataFrame(saved["speed_tests"]), pd.DataFrame(saved["pooled"])
    t = tests.set_index("test")
    pl = pooled.iloc[0]
    rows = [("Wide receivers", "all routes · pre-registered", t.loc["K2"], True),
            ("Wide receivers", "deep routes · exploratory", t.loc["WR deep"], False),
            ("Defensive backs", "deep throws · pre-registered", t.loc["V1"], True),
            ("WR deep + DB combined", "fixed-effect pooling · exploratory", pl, None)]

    fig, ax = plt.subplots(figsize=(9, 4.4))
    fig.subplots_adjust(top=0.74, left=0.40, right=0.78)
    ax.axvline(0, color=INK2, lw=1, zorder=1)
    for y, (name, sub, e, prereg) in zip([3, 2, 1, 0], rows):
        n, r, lo, hi = int(e["n"]), float(e["r"]), float(e["ci_low"]), float(e["ci_high"])
        pooled_row = prereg is None
        color = INK if pooled_row else BLUE
        ax.plot([lo, hi], [y, y], color=color, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter([r], [y], s=85, marker="D" if pooled_row else "o",
                   color=color if prereg else SURFACE, edgecolor=color, linewidth=2, zorder=3)
        ax.text(-0.04, y + 0.08, name, fontsize=11, color=INK, ha="right", va="bottom", weight="bold" if pooled_row else "normal",
                transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(-0.04, y - 0.08, f"{sub} · n = {n}", fontsize=10, color=INK2, ha="right", va="top",
                transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(0.98, y, f"r = {r:.2f}  [{lo:.2f}, {hi:.2f}]".replace("-", "−"), fontsize=10.5, color=INK, ha="left", va="center",
                transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_ylim(-0.6, 3.6)
    ax.set_xlim(-0.3, 0.7)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Partial correlation with in-game top speed, holding tracked 40 speed fixed (95% CI)")
    _headline(fig, "Scouts' speed notes may carry a little information the 40 doesn't",
              "Filled: pre-registered primary tests (neither passed). Hollow: exploratory, chosen after looking.\n"
              "Effect size: scouts' 'fast' players beat their 40 by ~0.3 mph more than their 'slow' ones on deep plays.")
    _save(fig, "fig3_scout_speed_forest")


def fig4_scout_vs_stopwatch(con):
    """Scout speed verdict vs game speed relative to the 40's prediction (deep plays), WR and DB."""
    f, sc = ms.forty_top(con), ms.scout_speed(con)
    names = con.execute("SELECT nfl_id, display_name, nfl_position FROM players").df()
    wr = ms.wr_game_speed(con)[["nfl_id", "deep_top"]].dropna().merge(f, on="nfl_id").merge(sc, on="nfl_id").assign(group="WR")
    db = ms.db_game_speed(con).merge(f, on="nfl_id").merge(sc, on="nfl_id").merge(names, on="nfl_id")
    db = db[db.nfl_position.isin(["CB", "SS", "FS", "DB"])].drop(columns=["display_name", "nfl_position"]).assign(group="DB")
    d = pd.concat([wr, db]).merge(names[["nfl_id", "display_name"]], on="nfl_id")
    d["resid_mph"] = np.nan
    for g, t in d.groupby("group"):
        d.loc[t.index, "resid_mph"] = smf.ols("deep_top ~ forty_top", t).fit().resid * ms.MPH
    d["verdict"] = np.select([d.scout_speed < 0, d.scout_speed > 0], ["Scouts: slow", "Scouts: fast"], "Scouts: mixed")
    order = ["Scouts: slow", "Scouts: mixed", "Scouts: fast"]

    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(top=0.80)
    ax.axhline(0, color=INK2, lw=1, zorder=1)
    rng = np.random.default_rng(4)
    d["xpos"] = np.nan
    for gi, (g, color, label) in enumerate([("WR", BLUE, "Wide receivers"), ("DB", ORANGE, "Defensive backs")]):
        for i, v in enumerate(order):
            t = d[(d.group == g) & (d.verdict == v)]
            x = i + (gi - 0.5) * 0.28 + rng.uniform(-0.07, 0.07, len(t))
            d.loc[t.index, "xpos"] = x
            ax.scatter(x, t.resid_mph, s=34, color=color, edgecolor=SURFACE, linewidth=1.2, zorder=3,
                       label=label if i == 0 else None)
            if len(t):
                m = t.resid_mph.mean()
                ax.plot([i + (gi - 0.5) * 0.28 - 0.11, i + (gi - 0.5) * 0.28 + 0.11], [m, m], color=INK, lw=2.2, zorder=4)
    for name, dx, dy, ha in [("Andrei Iosivas", -14, -26, "right"), ("Terrion Arnold", 12, 6, "left")]:
        p = d[d.display_name == name]
        if len(p):
            _label(ax, float(p.xpos.iloc[0]), float(p.resid_mph.iloc[0]), name, dx=dx, dy=dy, ha=ha)
    counts = d.groupby("verdict").size()
    ax.set_xticks(range(3), [f"{v}\n(n = {counts.get(v, 0)})" for v in order])
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylabel("Game top speed minus the 40's prediction (mph)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.text(2.55, ax.get_ylim()[1] * 0.92, "faster than his 40 predicts ↑", fontsize=8.5, color=MUTED, ha="right")
    _headline(fig, "Beyond their 40 times, scouts' 'fast' players outrun their 'slow' ones by ~0.3 mph on deep plays",
              "Speed beyond what each player's 40 predicts. WR vertical routes; DB coverage on throws ≥ 15 yd. Black bars = group means.")
    _save(fig, "fig4_scout_vs_stopwatch")
    return d


def fig5_reliability(con):
    """Repeat reliability of tracked measures, within drill and Combine year."""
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
                "three cone": "3-cone", "short shuttle": "short shuttle"}.get(name, name)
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
    scan["n"] = a.groupby("drill").size()
    scan = scan.sort_values("Top speed", ascending=False)

    fig, ax = plt.subplots(figsize=(9, 0.42 * len(scan) + 2.5))
    fig.subplots_adjust(top=1 - 1.75 / (0.42 * len(scan) + 2.5), left=0.30)
    vals = scan[M].to_numpy()
    ax.imshow(np.clip(vals, 0, 1), cmap="Blues", vmin=0, vmax=1.45, aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            v = vals[i, j]
            star = "*" if (scan.index[i] == "WR gauntlet" and M[j] == "Peak braking") else ""
            ax.text(j, i, f"{v:.2f}{star}".replace("-", "\u2212"), ha="center", va="center", fontsize=10.5, color=INK,
                    weight="bold" if v >= 0.7 else "normal")
            if v >= 0.7:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor=INK, lw=1.6))
    ax.set_xticks(range(len(M)), [m.replace(" ", "\n", 1) for m in M], fontsize=10.5, color=INK)
    ax.set_yticks(range(len(scan)), [f"{d}  (n = {n})" for d, n in zip(scan.index, scan.n)], fontsize=10.5, color=INK)
    ax.xaxis.tick_top()
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    _headline(fig, "What 10 Hz Combine tracking can measure: top speed, not much else",
              "Correlation between a player's 1st and 2nd attempt: same drill, same Combine year.\n"
              "Outlined: ≥ 0.7, good enough to rank players. Drills with 29–42 players are uncertain by about ±0.3.")
    fig.text(0.012, 0.005, "* Reflects each receiver's habitual turn angle; at equal angles it falls to ~0.2.",
             fontsize=10, color=INK2, va="bottom")
    _save(fig, "fig5_reliability")


def fig_speed_production(con):
    """Amendment 7: untargeted-route game speed vs yards per route run, by route mix (WR)."""
    import production as pr
    names = con.execute("SELECT nfl_id, display_name FROM players").df()
    d = pr.production_table(con).merge(pr.route_mix(con), on="nfl_id").merge(names, on="nfl_id")
    d["deep"] = d.vert_share > d.vert_share.median()
    fig, ax = plt.subplots(figsize=(9, 5.3))
    fig.subplots_adjust(top=0.78)
    groups = [(False, "Fewer vertical routes", BLUE, "o"), (True, "More vertical routes", ORANGE, "^")]
    for deep, lab, col, mk in groups:
        g = d[d.deep == deep]
        ax.scatter(g.game_top_mph, g.yprr, s=44 if mk == "o" else 58, color=col, marker=mk, edgecolor=SURFACE, linewidth=1.5, zorder=3,
                   label=f"{lab} (n = {len(g)})")
    for deep, lab, col, mk in groups:
        g = d[d.deep == deep]
        mx, my = g.game_top_mph.mean(), g.yprr.mean()
        ax.scatter([mx], [my], s=170, color=col, marker="D", edgecolor=INK, linewidth=1.4, zorder=5)
        ax.annotate(f"{lab.split()[0]} vertical routes, average:\n{mx:.1f} mph, {my:.2f} yd/route", (mx, my),
                    xytext=(18.15, 2.45) if deep else (16.55, 2.75), ha="center", fontsize=10, color=INK, weight="bold",
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.9, shrinkA=2, shrinkB=7), zorder=6)
    p = d[d.display_name == "Puka Nacua"]
    if len(p):
        _label(ax, float(p.game_top_mph.iloc[0]), float(p.yprr.iloc[0]), "Puka Nacua", dx=10, dy=-4)
    r = d.game_top_mph.corr(d.yprr)
    ax.set_xlabel("In-game top speed on untargeted routes (mph)")
    ax.set_ylabel("Yards per route run")
    ax.legend(loc="upper right", frameon=False, fontsize=10.5, labelcolor=INK2)
    _headline(fig, "Faster receivers ran more deep routes, not more yards per route",
              f"Wide receivers, first 1–3 seasons (n = {len(d)}). Overall r = {r:.2f}.".replace("-", "−") + " With route mix held fixed: 0.09 (exploratory).\n"
              "Vertical routes = go, post, corner, wheel; receivers split at the median share. Diamonds: group averages.")
    _save(fig, "fig_speed_production")
    return d


def fig_getoff(rush_tests=None, getoff_tests=None, checks=None):
    """Pass-rush get-off: what predicts it before the draft, and whether it predicts pressure.
    `rush_tests` = analysis.pass_rush(), `getoff_tests` = analysis.scouts_getoff()[0], `checks` = production.panel_checks()
    (adds the edge/interior-adjusted pressure row). Each r is signed so that
    positive means the predictor points the expected way (e.g. a quicker split with a quicker get-off)."""
    import analysis
    if rush_tests is None:
        con = data.connect()
        rush_tests = analysis.pass_rush(con)
    if getoff_tests is None:
        import json
        saved = json.loads((data.ROOT / "kaggle" / "scouting_results.json").read_text(encoding="utf-8"))
        getoff_tests = pd.DataFrame(saved["getoff_tests"])
    t, g = rush_tests.set_index("test"), getoff_tests.set_index("test")
    flip = lambda e: (-float(e["r"]), -float(e["ci_high"]), -float(e["ci_low"]), int(e["n"]))  # noqa: E731
    keep = lambda e: (float(e["r"]), float(e["ci_low"]), float(e["ci_high"]), int(e["n"]))  # noqa: E731
    rows = [("Before the draft → in-game get-off", None, None, None),
            ("Official 10-yd split (stopwatch)", "pre-registered", keep(t.loc["D0"]), True),
            ("10-yd split, get-off adjusted for alignment", "pre-registered robustness check", keep(t.loc["D0 robustness"]), True),
            ("Tracked 40 burst, beyond the split", "pre-registered", keep(t.loc["D1"]), True),
            ("Scouts' get-off grade", "pre-registered", flip(g.loc["G1"]), True),
            ("In-game get-off → pressure", None, None, None),
            ("Quicker get-off, more pressure", "exploratory", flip(t.loc["exploratory"]), False)]
    if checks is not None:
        c = checks.set_index("test").loc["C2"]
        rows.append(("Same, edge vs. edge and interior vs. interior", "exploratory", keep(c), False))
    fig, ax = plt.subplots(figsize=(9, 5.0 + 0.45 * (checks is not None)))
    fig.subplots_adjust(top=0.78, left=0.42, right=0.76)
    ax.axvline(0, color=INK2, lw=1, zorder=1)
    ys = list(range(len(rows)))[::-1]
    for y, (name, sub, e, prereg) in zip(ys, rows):
        if e is None:
            ax.text(-0.04, y - 0.1, name, fontsize=11.5, color=INK, weight="bold", ha="right", va="center",
                    transform=ax.get_yaxis_transform(), clip_on=False)
            continue
        r, lo, hi, n = e
        ax.plot([lo, hi], [y, y], color=BLUE, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter([r], [y], s=85, color=BLUE if prereg else SURFACE, edgecolor=BLUE, linewidth=2, zorder=3)
        ax.text(-0.04, y + 0.08, name, fontsize=11, color=INK, ha="right", va="bottom",
                transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(-0.04, y - 0.08, f"{sub} · n = {n}", fontsize=10, color=INK2, ha="right", va="top",
                transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(1.02, y, f"r = {r:.2f}  [{lo:.2f}, {hi:.2f}]".replace("-", "\u2212"), fontsize=10.5, color=INK,
                ha="left", va="center", transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlim(-0.45, 0.75)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Correlation, signed so positive = the expected direction (95% CI)")
    _headline(fig, "Get-off predicts pressure, but little before the draft predicts get-off",
              "Pass rushers (DE, DT, NT, OLB), first 1–3 seasons. Filled: pre-registered. Hollow: exploratory.\n"
              "Only the stopwatch's 10-yard split shows a link, and only with the finer alignment adjustment.")
    _save(fig, "fig_getoff")


def fig_getoff_race(con, names=("Will Anderson", "Austin Booker")):
    """Field view of get-off: two edge rushers' typical first second after the snap, as a race in two lanes.
    Median upfield distance from his own starting spot at each 0.1 s, over all his regular-season pass-rush snaps."""
    import analysis
    ids = con.execute("SELECT nfl_id, display_name FROM players").df()
    ids = ids[ids.display_name.isin(names)].set_index("display_name").nfl_id
    rows = []
    for name in names:
        nid = int(ids[name])
        f = con.execute(f"""
            WITH snaps AS (SELECT pp.game_id, pp.play_id FROM player_play pp
                           WHERE pp.nfl_id = {nid} AND pp.player_get_off IS NOT NULL AND pp.pass_result IS NOT NULL),
                 t0 AS (SELECT game_id, play_id, MIN(time) AS ts FROM game_tracking
                        WHERE nfl_id = {nid} AND event = 'ball_snap' GROUP BY 1, 2)
            SELECT gt.game_id, gt.play_id, gt.time, gt.x, pp.play_direction
            FROM game_tracking gt JOIN snaps USING (game_id, play_id) JOIN t0 USING (game_id, play_id)
            JOIN player_play pp ON pp.game_id = gt.game_id AND pp.play_id = gt.play_id AND pp.nfl_id = {nid}
            WHERE gt.nfl_id = {nid} AND gt.time >= t0.ts ORDER BY gt.game_id, gt.play_id, gt.time""").df()
        for (_, _), g in f.groupby(["game_id", "play_id"]):
            if len(g) < 11:
                continue
            x = g.x.to_numpy()[:11]
            up = (x[0] - x) if g.play_direction.iloc[0] == "right" else (x - x[0])
            rows.append({"name": name, **{i: up[i] for i in range(11)}})
    d = pd.DataFrame(rows)
    med = d.groupby("name")[list(range(11))].median()
    nsnaps = d.groupby("name").size()
    rt = analysis.rusher_table(con).merge(con.execute("SELECT nfl_id, display_name FROM players").df(), on="nfl_id").set_index("display_name")

    fig, ax = plt.subplots(figsize=(9, 3.9))
    fig.subplots_adjust(top=0.70, bottom=0.17, left=0.03, right=0.97)
    xmax = float(med.max().max()) + 0.6
    ax.set_xlim(-1.2, xmax + 0.2)
    ax.set_ylim(-0.6, 1.9)
    for v in np.arange(0, xmax + 0.2, 1):
        ax.axvline(v, color=GRID, lw=1, zorder=0)
    ax.axvline(0, color=INK, lw=1.4, ls="--", zorder=1)
    ax.text(-0.05, 1.82, "his starting spot", ha="right", va="top", fontsize=10, color=INK2)
    lanes = {names[0]: 1.2, names[1]: 0.2}
    for name, col in zip(names, [BLUE, ORANGE]):
        yv = lanes[name]
        pts = med.loc[name].to_numpy()
        ax.plot(pts, [yv] * 11, color=col, lw=2, zorder=2)
        ax.scatter(pts, [yv] * 11, s=[30] * 5 + [90] + [30] * 4 + [110], color=col, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        for i, lab in [(5, "0.5 s"), (10, "1.0 s")]:
            ax.annotate(f"{lab}: {pts[i]:.1f} yd", (pts[i], yv), xytext=(0, 11), textcoords="offset points",
                        ha="center", fontsize=10.5, color=INK, weight="bold" if i == 10 else "normal")
        r = rt.loc[name]
        ax.text(-1.15, yv, f"{name}\nget-off {r.get_off:.2f} s · pressure {100 * r.pressure_rate:.0f}%",
                ha="left", va="center", fontsize=10.5, color=INK)
    ax.set_yticks([])
    ax.set_xticks(range(0, int(xmax) + 1))
    ax.set_xticklabels([f"{v} yd" for v in range(0, int(xmax) + 1)])
    ax.grid(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_xlabel("Distance upfield from his starting spot, toward the quarterback")
    a, b = med.loc[names[0], 10], med.loc[names[1], 10]
    _headline(fig, f"One second after the snap, {names[0].split()[-1]} is {a - b:.1f} yards further upfield than {names[1].split()[-1]}",
              f"Edge rushers, every regular-season pass-rush snap ({nsnaps[names[0]]} and {nsnaps[names[1]]}). "
              "Dots: median position every 0.1 s after the snap.\nGet-off is each rusher's median; pressure rate is per pass rush.")
    _save(fig, "fig_getoff_race")
    return med


def fig_draft_card(con, name="Andrei Iosivas"):
    """The trust guide applied to one WR prospect, as a draft-week card, with what his first seasons showed.
    Needs the scouting tags (scouting.load_all_tags)."""
    import production as pr
    import scouting
    pl = con.execute("SELECT nfl_id, display_name, draft_year, draft_overall_pick FROM players").df()
    p = pl[pl.display_name == name].iloc[0]
    nid = int(p.nfl_id)
    wrs = con.execute("SELECT nfl_id FROM players WHERE nfl_position = 'WR'").df().nfl_id

    def pct(series, v):
        k = int(round(100 * (series < v).mean()))
        return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"
    f = ms.forty_top(con)
    f = f[f.nfl_id.isin(wrs)].assign(mph=lambda t: t.forty_top * ms.MPH)
    g = ms.gauntlet_top(con).assign(mph=lambda t: t.gauntlet_top * ms.MPH)
    fm, gm = float(f.loc[f.nfl_id == nid, "mph"].iloc[0]), float(g.loc[g.nfl_id == nid, "mph"].iloc[0])
    cr = con.execute(f"SELECT forty FROM combine_results WHERE nfl_id = {nid}").fetchone()[0]
    tags = scouting.load_all_tags()
    tg = tags[tags.nfl_id == nid].groupby("trait").polarity.mean()
    word = lambda v: "negative" if v < 0 else ("positive" if v > 0 else "mixed")  # noqa: E731
    w = ms.wr_game_speed(con).merge(ms.forty_top(con), on="nfl_id").dropna(subset=["deep_top"])
    w["res"] = smf.ols("deep_top ~ forty_top", w).fit().resid * ms.MPH
    deep_res = float(w.loc[w.nfl_id == nid, "res"].iloc[0])
    y = pr.yprr(con)
    m = pr.route_mix(con)
    m = m[m.nfl_id.isin(y.nfl_id)]
    vs, yp = float(m.loc[m.nfl_id == nid, "vert_share"].iloc[0]), float(y.loc[y.nfl_id == nid, "yprr"].iloc[0])

    rows = [
        ("Top speed", f"40 peak {fm:.1f} mph ({pct(f.mph, fm)} pct of WRs; ran {cr:.2f})",
         f"Scouts: speed note {word(tg.get('top_speed', 0))}", "TRUST THE 40", "Conflict: re-watch deep reps"),
        ("Gauntlet speed", f"{gm:.1f} mph ({pct(g.mph, gm)} pct)", "", "IGNORE", "Doesn't carry into games"),
        ("Agility / routes", "No reliable 10 Hz measure", f"Scouts: route sharpness {word(tg.get('route_sharpness', 0))}",
         "FILM ONLY", "Scout view, unvalidated"),
        ("Usage and yards", "Faster 40s get more vertical routes", "", "EXPECT ROLE", "Don't project yards"),
        ("In season", "Separation stable after ~200 routes", "", "CHECK", "Switch to NFL tracking"),
    ]
    fig = plt.figure(figsize=(9, 6.4))
    _headline(fig, f"A draft-week card: {name} (WR, {p.draft_year} draft, pick {int(p.draft_overall_pick)})",
              "The trust guide applied to one prospect's pre-draft profile, chosen after the fact as an illustration;\n"
              "the bottom panel shows what his first seasons showed.")
    ax = fig.add_axes([0.012, 0.29, 0.976, 0.49])
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, len(rows) - 0.5)
    ax.axis("off")
    cols = [0.0, 0.18, 0.58, 0.77]
    for j, h in enumerate(["Trait", "What the data says", "Verdict", "Why"]):
        ax.text(cols[j], len(rows) - 0.25, h, fontsize=10.5, color=INK2, weight="bold", va="bottom")
    for i, (trait, sensor, scout, verdict, why) in enumerate(rows):
        yv = len(rows) - 1 - i
        ax.axhline(yv + 0.45, color=GRID, lw=1)
        ax.text(cols[0], yv, trait, fontsize=11, color=INK, weight="bold", va="center")
        ax.text(cols[1], yv + (0.13 if scout else 0), sensor, fontsize=10.5, color=INK, va="center")
        if scout:
            ax.text(cols[1], yv - 0.2, scout, fontsize=10.5, color=INK2, va="center")
        ax.text(cols[2], yv, verdict, fontsize=10.5, color=INK, weight="bold", va="center",
                bbox=dict(boxstyle="round,pad=0.35", fc="#e8f0fb", ec=BLUE, lw=1))
        ax.text(cols[3], yv, why, fontsize=10.5, color=INK, va="center")
    bx = fig.add_axes([0.012, 0.03, 0.976, 0.22])
    bx.axis("off")
    bx.add_patch(plt.Rectangle((0, 0), 1, 1, transform=bx.transAxes, fc="#f3f2ee", ec=GRID, lw=1))
    bx.text(0.015, 0.80, "What happened (first seasons)", fontsize=11, weight="bold", color=INK, transform=bx.transAxes, va="center")
    bx.text(0.015, 0.47, f"Deep-route speed {abs(deep_res):.1f} mph {'below' if deep_res < 0 else 'above'} what his 40 predicts: "
                         "the scouts' flag held.", fontsize=10.5, color=INK, transform=bx.transAxes, va="center")
    bx.text(0.015, 0.17, f"Vertical-route share {pct(m.vert_share, vs)} percentile; {yp:.2f} yards per route run "
                         f"({pct(y.yprr, yp)} percentile).", fontsize=10.5, color=INK, transform=bx.transAxes, va="center")
    _save(fig, "fig_draft_card")


if __name__ == "__main__":
    which = set(sys.argv[1:]) or {"fig2", "fig3", "fig5", "figprod", "figgetoff"}
    con = data.connect()
    if "fig2" in which:
        fig2_speed(con)
    if "fig3" in which:
        fig3_forest()
    if "fig4" in which:
        d = fig4_scout_vs_stopwatch(con)
        for name in ["Andrei Iosivas", "Terrion Arnold"]:
            p = d[d.display_name == name]
            print(name, p[["group", "scout_speed", "resid_mph"]].round(2).to_dict("records"))
        print(d.groupby(["group", "verdict"]).resid_mph.agg(["count", "mean"]).round(2))
    if "fig5" in which:
        fig5_reliability(con)
    if "figprod" in which:
        fig_speed_production(con)
    if "figcard" in which:
        fig_draft_card(con)
    if "figrace" in which:
        print(fig_getoff_race(con).round(2))
    if "figgetoff" in which:
        import analysis
        import production
        fig_getoff(checks=production.panel_checks(con, production.production_table(con), analysis.rusher_table(con)))

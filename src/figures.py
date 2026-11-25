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
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 0,
    "ytick.major.size": 0, "axes.axisbelow": True,
})


def _headline(fig, title, subtitle):
    fig.text(0.012, 0.975, title, fontsize=13, weight="bold", color=INK, va="top")
    fig.text(0.012, 0.915, subtitle, fontsize=9.5, color=INK2, va="top")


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
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, color=INK, ha=ha,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8, shrinkA=0, shrinkB=4))


def fig2_speed(con):
    """40 top speed vs gauntlet top speed as predictors of in-game top speed (WR)."""
    names = con.execute("SELECT nfl_id, display_name FROM players").df()
    d = (ms.wr_game_speed(con).merge(ms.forty_top(con), on="nfl_id").merge(ms.gauntlet_top(con), on="nfl_id")
         .merge(names, on="nfl_id"))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    fig.subplots_adjust(top=0.80, wspace=0.08)
    for ax, col, title in [(axes[0], "forty_top", "Tracked 40-yard dash top speed"),
                           (axes[1], "gauntlet_top", "Gauntlet top speed (while catching)")]:
        x, y = d[col] * ms.MPH, d.game_top * ms.MPH
        r = x.corr(y)
        ax.scatter(x, y, s=42, color=BLUE, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        b = np.polyfit(x, y, 1)
        xs = np.linspace(x.min(), x.max(), 50)
        ax.plot(xs, np.polyval(b, xs), color=BLUE, lw=2, zorder=2)
        ax.set_title(f"{title}   r = {r:.2f}", loc="left", fontsize=10.5, color=INK)
        ax.set_xlabel("Combine (mph)")
        p = d[d.display_name == "Puka Nacua"]
        if len(p):
            _label(ax, float(p[col].iloc[0] * ms.MPH), float(p.game_top.iloc[0] * ms.MPH), "Puka Nacua", dx=-8, dy=-14, ha="right")
    axes[0].set_ylabel("In-game top speed (mph)")
    _headline(fig, "Sprint speed carries into NFL games. Gauntlet speed doesn't.",
              f"Rookie wide receivers (n = {len(d)}). In-game top speed = mean of each player's fastest third of routes.")
    _save(fig, "fig2_speed_translation")


def fig3_forest(wr=(51, 0.26), db=(35, 0.26)):
    """Scout speed judgment → game speed beyond the 40: WR, DB, pooled (notebook 06).
    Pass (n, r) for each group to draw from freshly computed results."""
    rows = [("Wide receivers", "deep routes", wr[0], wr[1]), ("Defensive backs", "deep throws · replication", db[0], db[1])]
    est = []
    for name, sub, n, r in rows:
        se = 1 / np.sqrt(n - 4)
        est.append((name, sub, n, r, np.tanh(np.arctanh(r) - 1.96 * se), np.tanh(np.arctanh(r) + 1.96 * se), 1 / se ** 2))
    z = np.average([np.arctanh(e[3]) for e in est], weights=[e[6] for e in est])
    se = 1 / np.sqrt(sum(e[6] for e in est))
    pooled = ("Both groups combined", "fixed-effect pooling", 86, np.tanh(z), np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se))

    fig, ax = plt.subplots(figsize=(9, 3.3))
    fig.subplots_adjust(top=0.72, left=0.34, right=0.80)
    ax.axvline(0, color=INK2, lw=1, zorder=1)
    ys = [2, 1, 0]
    for y, e in zip(ys, est + [pooled]):
        name, sub, n, r, lo, hi = e[:6]
        pooled_row = y == 0
        ax.plot([lo, hi], [y, y], color=INK if pooled_row else BLUE, lw=2.2, solid_capstyle="round", zorder=2)
        ax.scatter([r], [y], s=110 if pooled_row else 70, marker="D" if pooled_row else "o",
                   color=INK if pooled_row else BLUE, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        ax.text(-0.78, y + 0.08, name, fontsize=10, color=INK, ha="left", va="bottom", weight="bold" if pooled_row else "normal",
                transform=ax.transData, clip_on=False)
        ax.text(-0.78, y - 0.08, f"{sub} · n = {n}", fontsize=8.5, color=INK2, ha="left", va="top", clip_on=False)
        ax.text(0.98, y, f"r = {r:.2f}  [{lo:.2f}, {hi:.2f}]", fontsize=9.5, color=INK, ha="left", va="center",
                transform=ax.get_yaxis_transform(), clip_on=False)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlim(-0.3, 0.65)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Partial correlation with in-game top speed, holding tracked 40 speed fixed (95% CI)")
    _headline(fig, "Scouts' speed notes carry a little information the 40 doesn't",
              "Two independent position groups give the same estimate; together they exclude zero. Suggestive, not proven.")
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
    for gi, (g, color, label) in enumerate([("WR", BLUE, "Wide receivers"), ("DB", ORANGE, "Defensive backs")]):
        for i, v in enumerate(order):
            t = d[(d.group == g) & (d.verdict == v)]
            x = i + (gi - 0.5) * 0.28 + rng.uniform(-0.07, 0.07, len(t))
            ax.scatter(x, t.resid_mph, s=34, color=color, edgecolor=SURFACE, linewidth=1.2, zorder=3,
                       label=label if i == 0 else None)
            if len(t):
                m = t.resid_mph.mean()
                ax.plot([i + (gi - 0.5) * 0.28 - 0.11, i + (gi - 0.5) * 0.28 + 0.11], [m, m], color=INK, lw=2.2, zorder=4)
    for name, dx, ha in [("Andrei Iosivas", 10, "left"), ("Terrion Arnold", 10, "left")]:
        p = d[d.display_name == name]
        if len(p):
            i = order.index(p.verdict.iloc[0]) + ((0 if p.group.iloc[0] == "WR" else 1) - 0.5) * 0.28
            _label(ax, i, float(p.resid_mph.iloc[0]), name, dx=dx, dy=0, ha=ha)
    counts = d.groupby("verdict").size()
    ax.set_xticks(range(3), [f"{v}\n(n = {counts.get(v, 0)})" for v in order])
    ax.set_xlim(-0.6, 2.6)
    ax.set_ylabel("Game top speed vs. 40-based prediction (mph)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.text(2.55, ax.get_ylim()[1] * 0.92, "faster than his 40 predicts ↑", fontsize=8.5, color=MUTED, ha="right")
    _headline(fig, "Scouts' speed calls line up, modestly, with game speed the 40 doesn't explain",
              "Deep plays only (WR vertical routes; DB coverage on throws ≥ 15 yd). Black bars = group means.")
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

    fig, ax = plt.subplots(figsize=(9, 0.42 * len(scan) + 1.9))
    fig.subplots_adjust(top=1 - 1.15 / (0.42 * len(scan) + 1.9), left=0.30)
    vals = scan[M].to_numpy()
    ax.imshow(np.clip(vals, 0, 1), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i in range(vals.shape[0]):
        for j in range(vals.shape[1]):
            v = vals[i, j]
            star = "*" if (scan.index[i] == "WR gauntlet" and M[j] == "Peak braking") else ""
            ax.text(j, i, f"{v:.2f}{star}", ha="center", va="center", fontsize=9, color="white" if v > 0.6 else INK)
    ax.set_xticks(range(len(M)), [m.replace(" ", "\n", 1) for m in M], fontsize=9, color=INK)
    ax.set_yticks(range(len(scan)), [f"{d}  (n = {n})" for d, n in zip(scan.index, scan.n)], fontsize=9, color=INK)
    ax.xaxis.tick_top()
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    _headline(fig, "What 10 Hz Combine tracking can measure: top speed, not much else",
              "Correlation between a player's 1st and 2nd attempt of the same drill, same Combine year. "
              "≥ 0.7 good · < 0.5 mostly noise.")
    fig.text(0.012, 0.005, "* Reflects each receiver's habitual turn angle at the end of the drill; at equal angles it falls to ~0.2.",
             fontsize=8.5, color=INK2, va="bottom")
    _save(fig, "fig5_reliability")


if __name__ == "__main__":
    which = set(sys.argv[1:]) or {"fig2", "fig3", "fig4", "fig5"}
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

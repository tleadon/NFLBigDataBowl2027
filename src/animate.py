"""Side-by-side animation: a player's Combine drill rep next to one of his NFL
plays, each with a live speed trace underneath. Tracking data only (no film).

Usage:
    python src/animate.py "Puka Nacua"                          # fastest gauntlet rep + fastest game play
    python src/animate.py "Will Anderson" --drill FORTY_YARD_DASH
    python src/animate.py "Jalin Hyatt" --game 2023091000 --play 1234
    python src/animate.py "Anthony Johnson/CB" --out my.gif

Output goes to outputs/animations/ (git-ignored; commit only final picks).
"""
import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data  # noqa: E402

OUT = data.ROOT / "outputs" / "animations"
MPH = 2.04545
DT = 0.1
# validated categorical palette, slots 1-2, plus text/grid tokens
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID, FIELD = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"


def find_player(con, query: str) -> pd.Series:
    name, _, pos = query.partition("/")
    p = con.execute("SELECT nfl_id, display_name, nfl_position, draft_year FROM players").df()
    hits = p[p.display_name.str.contains(name.strip(), case=False, regex=False)]
    if pos:
        hits = hits[hits.nfl_position.str.upper() == pos.strip().upper()]
    if len(hits) != 1:
        raise SystemExit(f"{len(hits)} players match {query!r}: " + ", ".join(
            f"{r.display_name}/{r.nfl_position}" for r in hits.itertuples()))
    return hits.iloc[0]


def combine_rep(con, nfl_id: int, drill: str | None) -> tuple[pd.DataFrame, str]:
    """The player's fastest rep of `drill` (default: gauntlet if run, else the 40),
    rotated so the opening direction of travel points right and starting at (0, 0)."""
    reps = con.execute(f"""SELECT event_id, drill_name, MAX(s) AS top FROM combine_tracking
                           WHERE nfl_id = {nfl_id} GROUP BY 1, 2""").df()
    if reps.empty:
        raise SystemExit("No Combine tracking for this player.")
    if drill is None:
        drill = "GAUNTLET_DRILL" if (reps.drill_name == "GAUNTLET_DRILL").any() else "FORTY_YARD_DASH"
    pick = reps[reps.drill_name == drill].sort_values("top", ascending=False)
    if pick.empty:
        raise SystemExit(f"Player has no {drill} rep. Available: {sorted(reps.drill_name.unique())}")
    ev = pick.event_id.iloc[0]
    f = con.execute(f"SELECT time, x, y, s FROM combine_tracking WHERE event_id = '{ev}' ORDER BY time").df()
    x, y = f.x.to_numpy() - f.x.iloc[0], f.y.to_numpy() - f.y.iloc[0]
    k = int(min(len(x) - 1, max(5, np.argmax(f.s.to_numpy() > 0.6 * f.s.max()))))
    ang = np.arctan2(y[k], x[k])
    f["px"] = x * np.cos(-ang) - y * np.sin(-ang)
    f["py"] = x * np.sin(-ang) + y * np.cos(-ang)
    f["t"] = np.arange(len(f)) * DT
    return f, drill.replace("_", " ").title().replace("Drill", "drill")


def game_play(con, nfl_id: int, game_id: int | None, play_id: int | None) -> tuple[pd.DataFrame, pd.Series]:
    """One regular-season play (default: the play where he sustained his highest
    speed for 0.5 s, so single-frame sensor spikes can't pick the play), standardized so the offense moves left to right. Frames from 0.5 s
    before the snap to 6 s after."""
    if game_id is None:
        best = con.execute(f"""
            WITH w AS (SELECT gt.game_id, gt.play_id,
                              MIN(gt.s) OVER (PARTITION BY gt.game_id, gt.play_id ORDER BY gt.time
                                              ROWS BETWEEN 2 PRECEDING AND 2 FOLLOWING) AS sustained
                       FROM game_tracking gt
                       JOIN player_play pp ON pp.game_id = gt.game_id AND pp.play_id = gt.play_id AND pp.nfl_id = gt.nfl_id
                       WHERE gt.nfl_id = {nfl_id})
            SELECT game_id, play_id, MAX(sustained) AS top FROM w GROUP BY 1, 2 ORDER BY top DESC LIMIT 1""").df()
        if best.empty:
            raise SystemExit("No regular-season tracking for this player.")
        game_id, play_id = int(best.game_id.iloc[0]), int(best.play_id.iloc[0])
    meta = con.execute(f"""SELECT pp.*, g.season, g.week, g.home_team_abbr, g.visitor_team_abbr
                           FROM player_play pp JOIN games g USING (game_id) WHERE pp.game_id = {game_id}
                           AND pp.play_id = {play_id} AND pp.nfl_id = {nfl_id}""").df().iloc[0]
    f = con.execute(f"""SELECT time, x, y, s, event FROM game_tracking WHERE game_id = {game_id}
                        AND play_id = {play_id} AND nfl_id = {nfl_id} ORDER BY time""").df()
    snap = f.index[f.event == "ball_snap"]
    i0 = int(snap[0]) if len(snap) else 0
    f = f.iloc[max(0, i0 - 5): i0 + 61].reset_index(drop=True)
    if meta.play_direction == "left":
        f["x"], f["y"] = 120 - f.x, 53.3 - f.y
    # line of scrimmage in standardized coordinates (offense moving right)
    own = meta.yardline_side == meta.possession_team
    meta["los"] = 10 + meta.yardline_number if own else 110 - meta.yardline_number
    f["t"] = (np.arange(len(f)) - min(5, i0)) * DT  # 0 = snap
    return f, meta


def _style(ax):
    ax.set_facecolor(FIELD)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8, length=0)


def animate(query: str, drill: str | None = None, game_id: int | None = None, play_id: int | None = None,
            out: str | None = None, fps: int = 10, dpi: int = 90, headline: str | None = None,
            subtitle: str | None = None, notes: tuple[str, str] | None = None, intro_frames: int = 0) -> Path:
    """`notes` replace the live speed readouts on the finished frames. `intro_frames` > 0 opens the GIF on the
    finished picture (full traces) for that many frames before playing, so a static thumbnail tells the story."""
    con = data.connect()
    p = find_player(con, query)
    cf, drill_label = combine_rep(con, p.nfl_id, drill)
    gf, meta = game_play(con, p.nfl_id, game_id, play_id)

    fig = plt.figure(figsize=(11, 6.2), dpi=dpi, facecolor=FIELD)
    gs = fig.add_gridspec(2, 2, height_ratios=[3, 1.3], hspace=0.35, wspace=0.12, left=0.05, right=0.98, top=0.86, bottom=0.08)
    ax_c, ax_g = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    sp_c, sp_g = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1], sharey=None)
    for a in (ax_c, ax_g, sp_c, sp_g):
        _style(a)

    fig.text(0.05, 0.955, headline or p.display_name, fontsize=16, color=INK, weight="bold")
    fig.text(0.05, 0.912, subtitle or (f"{p.nfl_position} · {p.draft_year} draft · Combine rep (left) vs. NFL play (right), "
                                       "tracking data at 10 Hz"), fontsize=11.5, color=MUTED)

    # Combine panel: drill-relative yards, 5-yard grid
    pad = 3
    ax_c.set_xlim(cf.px.min() - pad, cf.px.max() + pad)
    ax_c.set_ylim(cf.py.min() - pad - 2, cf.py.max() + pad + 2)
    ax_c.set_aspect("equal")
    for v in np.arange(np.floor(cf.px.min() / 5) * 5, cf.px.max() + 5, 5):
        ax_c.axvline(v, color=GRID, lw=0.8, zorder=0)
    ax_c.set_xticks([]); ax_c.set_yticks([])
    ax_c.set_title(f"Combine · {drill_label}, fastest rep · grid lines 5 yd apart", loc="left", fontsize=12, color=INK)

    # Game panel: real field coordinates around the play, yard lines every 5
    x0, x1 = gf.x.min() - 6, gf.x.max() + 6
    y0, y1 = max(0, gf.y.min() - 6), min(53.3, gf.y.max() + 6)
    ax_g.set_xlim(x0, x1); ax_g.set_ylim(y0, y1); ax_g.set_aspect("equal")
    for v in np.arange(10, 111, 5):
        if x0 <= v <= x1:
            ax_g.axvline(v, color=GRID, lw=1.2 if v % 10 == 0 else 0.6, zorder=0)
            if v % 10 == 0 and 10 < v < 110:
                ax_g.text(v, y0 + 1, f"{50 - abs(v - 60)}", ha="center", fontsize=10, color=MUTED)
    if x0 <= meta.los <= x1:
        ax_g.axvline(meta.los, color=INK, lw=1.2, ls="--", zorder=1)
        ax_g.text(meta.los, y1 - 1, " line of scrimmage", fontsize=10, color=INK, va="top")
    ax_g.set_xticks([]); ax_g.set_yticks([])
    opp = meta.visitor_team_abbr if meta.team_abbr == meta.home_team_abbr else meta.home_team_abbr
    ax_g.set_title(f"NFL · {meta.season} week {meta.week} · {meta.team_abbr} vs {opp} · his fastest play",
                   loc="left", fontsize=12, color=INK)

    # speed traces (mph), same y-scale for both
    ymax = max(cf.s.max(), gf.s.max()) * MPH * 1.12
    for sp, f, color in ((sp_c, cf, BLUE), (sp_g, gf, ORANGE)):
        sp.plot(f.t, f.s * MPH, color=color, lw=1, alpha=0.25)
        sp.set_ylim(0, ymax); sp.set_xlim(f.t.min(), f.t.max())
        sp.grid(axis="y", color=GRID, lw=0.8)
        sp.set_ylabel("mph", color=MUTED, fontsize=10)
        sp.tick_params(labelsize=10)
    sp_c.set_xlabel("seconds from start of rep", color=MUTED, fontsize=10)
    sp_g.set_xlabel("seconds from snap", color=MUTED, fontsize=10)

    trail_c, = ax_c.plot([], [], color=BLUE, lw=2.5, solid_capstyle="round")
    dot_c, = ax_c.plot([], [], "o", ms=10, color=BLUE, mec="white", mew=2)
    trail_g, = ax_g.plot([], [], color=ORANGE, lw=2.5, solid_capstyle="round")
    dot_g, = ax_g.plot([], [], "o", ms=10, color=ORANGE, mec="white", mew=2)
    line_c, = sp_c.plot([], [], color=BLUE, lw=2)
    line_g, = sp_g.plot([], [], color=ORANGE, lw=2)
    lab_c = sp_c.text(0.01, 1.04, "", transform=sp_c.transAxes, fontsize=12, color=INK, va="bottom", weight="bold")
    lab_g = sp_g.text(0.01, 1.04, "", transform=sp_g.transAxes, fontsize=12, color=INK, va="bottom", weight="bold")
    top_c, top_g = cf.s.max() * MPH, gf.s.max() * MPH

    n = max(len(cf), len(gf)) + 10  # hold the last frame for 1 s

    def frame(i):
        done = i >= n - 1 - 10 or i < 0
        i = n - 1 if i < 0 else i
        ic, ig = min(i, len(cf) - 1), min(i, len(gf) - 1)
        trail_c.set_data(cf.px[: ic + 1], cf.py[: ic + 1]); dot_c.set_data([cf.px[ic]], [cf.py[ic]])
        trail_g.set_data(gf.x[: ig + 1], gf.y[: ig + 1]); dot_g.set_data([gf.x[ig]], [gf.y[ig]])
        line_c.set_data(cf.t[: ic + 1], cf.s[: ic + 1] * MPH)
        line_g.set_data(gf.t[: ig + 1], gf.s[: ig + 1] * MPH)
        if notes and done:
            lab_c.set_text(notes[0])
            lab_g.set_text(notes[1])
        else:
            lab_c.set_text(f"{cf.s[ic] * MPH:4.1f} mph   (peak {top_c:.1f})")
            lab_g.set_text(f"{gf.s[ig] * MPH:4.1f} mph   (peak {top_g:.1f})")
        return trail_c, dot_c, trail_g, dot_g, line_c, line_g, lab_c, lab_g

    OUT.mkdir(parents=True, exist_ok=True)
    path = Path(out) if out else OUT / f"{p.display_name.lower().replace(' ', '_').replace('.', '')}.gif"
    seq = [-1] * intro_frames + list(range(n))
    FuncAnimation(fig, frame, frames=seq, interval=1000 / fps, blit=True).save(path, writer=PillowWriter(fps=fps))
    plt.close(fig)
    return path


def fig1_nacua(out: str | None = None) -> Path:
    """Writeup Figure 1: opens on the finished picture with the two numbers the story rests on."""
    import measures as ms
    con = data.connect()
    p = find_player(con, "Puka Nacua")
    g = ms.gauntlet_top(con).sort_values("gauntlet_top", ascending=False).reset_index(drop=True)
    rank, n_g = int(g.index[g.nfl_id == p.nfl_id][0]) + 1, len(g)
    w = ms.wr_game_speed(con)
    pct = 100 * float(w.game_top.rank(pct=True)[w.nfl_id == p.nfl_id].iloc[0]) - 50 / len(w)  # mid-rank percentile
    cf, _ = combine_rep(con, p.nfl_id, "GAUNTLET_DRILL")
    gf, _ = game_play(con, p.nfl_id, None, None)
    ordinal = {1: "st", 2: "nd", 3: "rd"}.get(rank, "th")
    notes = (f"peak {cf.s.max() * MPH:.1f} mph · gauntlet speed {rank}{ordinal} of {n_g} receivers",
             f"peak {gf.s.max() * MPH:.1f} mph · typical game speed: {int(pct)}th pct")
    return animate("Puka Nacua", "GAUNTLET_DRILL", out=out or str(data.ROOT / "outputs" / "figures" / "writeup" / "fig1_nacua.gif"),
                   headline=f"Puka Nacua: {rank}{ordinal}-fastest in the gauntlet, {int(pct)}th percentile in games",
                   subtitle="WR · 2023 draft · fastest Combine gauntlet rep (left) vs. his fastest NFL play (right) · 10 Hz tracking",
                   notes=notes, intro_frames=20)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("player")
    ap.add_argument("--drill", help="e.g. GAUNTLET_DRILL, FORTY_YARD_DASH, BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION")
    ap.add_argument("--game", type=int)
    ap.add_argument("--play", type=int)
    ap.add_argument("--out")
    a = ap.parse_args()
    print(animate(a.player, a.drill, a.game, a.play, a.out))

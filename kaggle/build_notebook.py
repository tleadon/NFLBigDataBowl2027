"""Build the public Kaggle notebook from the repo's src/ modules.

    python kaggle/build_notebook.py            # writes kaggle/what_the_sensors_cant_see.ipynb

The notebook embeds the exact source of src/*.py (written to the working
directory at run time), so the published analysis is the repo's code, not a copy.
If the scouting-tag dataset isn't attached, the scouting sections show the
saved aggregate results in kaggle/scouting_results.json instead.
"""
import json
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
MODULES = ["convert_to_parquet", "data", "kinematics", "measures", "scouting", "analysis", "figures", "team_context", "production"]
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def build() -> Path:
    sources = {m: (ROOT / "src" / f"{m}.py").read_text(encoding="utf-8") for m in MODULES}
    saved = json.loads((ROOT / "kaggle" / "scouting_results.json").read_text(encoding="utf-8"))

    cells = [
        md("""# What the Sensors Can't See — companion notebook

Reproduces the main results and Figures 2–8 in the Big Data Bowl 2027 writeup *What the Sensors Can't See: Scouts, Combine tracking, and which number to trust for which trait*, from the competition files. Figure 1 and a few supporting results (the weight, draft-slot and single-writer checks, for example) come from the project repository.

**Sections**
1. Setup (installs nothing beyond `duckdb` if missing; converts the CSVs to Parquet)
2. What 10 Hz Combine tracking can measure (reliability)
3. Sprint speed vs. gauntlet speed → in-game speed
4. Early-career separation: how much belongs to the receiver
5. Pass rush: stopwatch, tracked burst and in-game get-off
6. Scouts vs. sensors (needs the scouting-tag dataset; otherwise shows the saved results)
7. Team context: how much of separation and get-off belongs to the team-season
8. Production: do game speed, separation and the 40 turn into yards per route? (pre-registered P1–P3)

Every hypothesis, metric definition and pass/fail threshold was committed to the project repository before it was tested; the pre-registration log (`HYPOTHESES.md`) records each test, including the ones that failed."""),

        md("## 1 · Setup"),
        code("""import os, sys, glob, subprocess, json, warnings
warnings.filterwarnings("ignore")

IN_KAGGLE = os.path.exists("/kaggle/input")
WORK = "/kaggle/working" if IN_KAGGLE else os.environ.get("BDB_WORK", os.path.abspath("bdb_work"))
# Converted competition data and the embedded modules go to scratch space that Kaggle does NOT publish
# as notebook output (the rules forbid redistributing the competition data). Only figures go to WORK.
SCRATCH = "/tmp/bdb" if IN_KAGGLE else os.path.join(os.path.dirname(WORK), "scratch")
os.makedirs(WORK, exist_ok=True); os.makedirs(SCRATCH, exist_ok=True)

if IN_KAGGLE:
    RAW = os.path.dirname(sorted(glob.glob("/kaggle/input/**/players.csv", recursive=True), key=len)[0])
    tag_files = glob.glob("/kaggle/input/**/scout_tags.csv", recursive=True)
    EXTERNAL = os.path.dirname(tag_files[0]) if tag_files else os.path.join(WORK, "no_scouting_tags")
else:
    RAW = os.environ["BDB_RAW_DIR"]
    EXTERNAL = os.environ.get("BDB_EXTERNAL_DIR", os.path.join(WORK, "no_scouting_tags"))
os.environ.update(BDB_RAW_DIR=RAW, BDB_PARQUET_DIR=os.path.join(SCRATCH, "parquet"),
                  BDB_EXTERNAL_DIR=EXTERNAL, BDB_FIG_DIR=os.path.join(WORK, "figures"))
HAVE_TAGS = os.path.exists(os.path.join(EXTERNAL, "scout_tags.csv"))

try:
    import duckdb  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "duckdb"], check=True)
print("competition data:", RAW)
print("scouting tags:", "attached" if HAVE_TAGS else "not attached (section 6 shows saved results)")"""),
        code("# The project's analysis modules, embedded verbatim from the repository's src/ folder\n"
             f"SOURCES = {json.dumps(sources)}\n"
             "SRC = os.path.join(SCRATCH, 'src'); os.makedirs(SRC, exist_ok=True)\n"
             "for name, text in SOURCES.items():\n"
             "    open(os.path.join(SRC, name + '.py'), 'w', encoding='utf-8').write(text)\n"
             "sys.path.insert(0, SRC)\n"
             "print('modules:', ', '.join(SOURCES))"),
        code("""import time
t0 = time.time()
import convert_to_parquet
convert_to_parquet.main()
print(f"converted in {time.time() - t0:.0f} s")

import pandas as pd
import data, analysis, figures, scouting
from IPython.display import Image, display
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 80)
con = data.connect()"""),

        md("""## 2 · What 10 Hz Combine tracking can measure

The sensors themselves are accurate: tracked 40 top speed matches the official 40 time and repeats almost perfectly. But within a position, official 10-yard splits differ by only a few hundredths of a second, less than one 0.1 s tracking frame, so short-area quickness is below what 10 Hz tracking can resolve."""),
        code("print(analysis.forty_validity(con))\nanalysis.within_position_split_sd(con)"),
        code("""scan = analysis.reliability_scan(con)
display(scan.round(2))
figures.fig5_reliability(con)
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig5_reliability.png")))"""),
        md("*Note on WR gauntlet peak braking:* its 0.57 reflects each receiver's habitual turn angle at the end of the drill; comparing receivers at equal turn angles it falls to about 0.2 (notebook 02 in the repository)."),

        md("## 3 · Sprint speed vs. gauntlet speed → in-game top speed (pre-registered S0, S1)"),
        code("""display(analysis.speed_translation(con))
figures.fig2_speed(con)
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig2_speed_translation.png")))"""),

        md("## 4 · Rookie separation: how much belongs to the receiver"),
        code("analysis.separation_player_share(con)"),

        md("## 5 · Pass rush: stopwatch, tracked burst and in-game get-off (pre-registered D0–D2)"),
        code("""rushers = analysis.rusher_table(con)
rush_tests = analysis.pass_rush(con, rushers)
rush_tests"""),
        md("**Get-off on the field:** two edge rushers' median position every 0.1 s after the snap (a clear quick/slow pair among edge rushers with 300+ snaps)."),
        code("""print(figures.fig_getoff_race(con).round(2))
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig_getoff_race.png")))"""),

        md("""## 6 · Scouts vs. sensors (pre-registered K1–K3, V1, G1–G3)

Pre-draft scouting reports (Pro Football Network) were coded into movement traits with polarity +1 / 0 / −1, blind to all player data, with an independent second coder passing a ≥ 70% agreement gate before each test. Only the codes are used; no report text."""),
        code(f"""SAVED = {json.dumps(saved)}
if HAVE_TAGS:
    tags = scouting.load_all_tags()
    speed_tests, pooled = analysis.scouts_speed(con, tags)
    sep_tests = analysis.scouts_separation(con, tags)
    getoff_tests, getoff_dist = analysis.scouts_getoff(con, tags, rushers)
else:
    speed_tests, pooled = pd.DataFrame(SAVED["speed_tests"]), pd.DataFrame(SAVED["pooled"])
    sep_tests, getoff_tests = pd.DataFrame(SAVED["sep_tests"]), pd.DataFrame(SAVED["getoff_tests"])
    getoff_dist = pd.Series(SAVED["getoff_dist"])
    print("Scouting-tag dataset not attached: showing the saved results of the full analysis.")
display(speed_tests); display(pooled)"""),
        code("""figures.fig3_forest(speed_tests, pooled)
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig3_scout_speed_forest.png")))
if HAVE_TAGS:
    figures.fig4_scout_vs_stopwatch(con)
    display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig4_scout_vs_stopwatch.png")))
    figures.fig_draft_card(con)  # the trust guide applied to one prospect (writeup Figure 8)
    display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig_draft_card.png")))"""),
        md("**Separation (WR):** neither scouts' agility judgments nor any tagged trait predicts early-career separation."),
        code("sep_tests"),
        md("**Pass-rush get-off (DL):** about two-thirds of scouts' get-off notes are positive and only 3 of 57 are critical, so their grade can't separate players."),
        code("display(getoff_tests)\nprint('distribution of scout get-off scores:', getoff_dist.to_dict())"),
        md("""## 7 · Team context (Amendment 6, exploratory)

A team-season bundles the coaching staff, quarterback and scheme. Crossed random effects (player + team-season) split each in-game measure's stable level into the player's part and the team-season's part. Teammates and players who changed teams make the split possible. CIs come from a 1,000-draw parametric bootstrap. Section 6's tests are then re-run with each player's team context as an extra control."""),
        code("""import team_context as tc
sep_routes, rush_snaps = tc.separation_routes(con), tc.getoff_snaps(con)
t1, sep_fit = tc.decompose(sep_routes, "resid")
t2, go_fit = tc.decompose(rush_snaps, "adj_align")
cols = ["players", "team_seasons", "plays", "team_share", "ci_low", "ci_high", "reliability_player_only"]
display(pd.DataFrame([t1, t2], index=["separation (T1)", "get-off (T2)"])[cols].astype(float).round(3))
if HAVE_TAGS:
    team_tests = tc.scouting_with_team(con, tags, rushers, sep_fit, go_fit, sep_routes, rush_snaps)
else:
    team_tests = pd.DataFrame(SAVED["team_tests"])
team_tests"""),
        md("""## 8 · Production: yards per route run (Amendment 7, pre-registered P1–P3)

Does a receiver's game speed, separation or tracked 40 turn into yards per route run? Speed and separation are measured only on routes where the receiver wasn't targeted, so a catch-and-run can't inflate both. All three tests failed. The diagnostics that follow are exploratory: E1, E2 and E3 were fixed before running, and the rows marked with a dash (and \"E1 | route mix\") were added while running them."""),
        code("""import production
prod = production.production_table(con)
prod_tests, prod_info = production.production_tests(con, prod)
print(prod_info)
display(prod_tests)
display(production.production_diagnostics(con, prod))
production.reviewer_checks(con, prod)"""),
        code("""figures.fig_speed_production(con)
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig_speed_production.png")))"""),
        md("""**Second-panel checks (exploratory, fixed before running):** does the 40 predict deep usage before the draft (C1), and does the get-off → pressure link survive comparing edge rushers with edge rushers and interior with interior (C2)?"""),
        code("""checks = production.panel_checks(con, prod, rushers)
display(checks); print(checks.attrs)
figures.fig_getoff(rush_tests, getoff_tests, checks)
display(Image(os.path.join(os.environ["BDB_FIG_DIR"], "fig_getoff.png")))"""),
        md("## Output check\nOnly our figures are written to the notebook's output folder; the converted competition data stays in temporary storage."),
        code("for root, _, files in os.walk(WORK):\n    for f in files:\n        print(os.path.relpath(os.path.join(root, f), WORK))"),
    ]
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    out = ROOT / "kaggle" / "what_the_sensors_cant_see.ipynb"
    nbf.write(nb, out)
    return out


def save_scouting_results() -> Path:
    """Compute the scouting results with the full local tag data and save aggregates only."""
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    import analysis
    import data
    import scouting
    con = data.connect()
    tags = scouting.load_all_tags()
    rushers = analysis.rusher_table(con)
    speed, pooled = analysis.scouts_speed(con, tags)
    sep = analysis.scouts_separation(con, tags)
    getoff, dist = analysis.scouts_getoff(con, tags, rushers)
    import team_context as tc
    sep_routes, rush_snaps = tc.separation_routes(con), tc.getoff_snaps(con)
    _, sep_fit = tc.decompose(sep_routes, "resid", boot=False)
    _, go_fit = tc.decompose(rush_snaps, "adj_align", boot=False)
    team = tc.scouting_with_team(con, tags, rushers, sep_fit, go_fit, sep_routes, rush_snaps)
    res = {"team_tests": team.to_dict("records"), "speed_tests": speed.to_dict("records"), "pooled": pooled.to_dict("records"),
           "sep_tests": sep.to_dict("records"), "getoff_tests": getoff.to_dict("records"),
           "getoff_dist": {str(k): int(v) for k, v in dist.items()}}
    out = ROOT / "kaggle" / "scouting_results.json"
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    import sys
    if "--save-results" in sys.argv or not (ROOT / "kaggle" / "scouting_results.json").exists():
        print(save_scouting_results())
    print(build())

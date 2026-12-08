# NFL Big Data Bowl 2027 — Plan

**Deadline: Jan 6, 2027, 23:59 UTC** (target submit: Jan 3). Open track.
Competition: <https://www.kaggle.com/competitions/nfl-big-data-bowl-2027>

## What we're being judged on

This is a judged writeup, not a leaderboard. NFL team analysts score one submission per team.

| Component | Weight | What it rewards |
|---|---|---|
| Football | 30% | Usable week-to-week by teams; handles football context; novel |
| Data Science | 30% | Correct; claims backed by data; appropriate models |
| Writeup | 20% | Clear, easy to follow, motivation well defined |
| Data Viz | 20% | Accessible, accurate, innovative |

Pass/fail gates: explicitly link **Combine tracking** to **regular-season** performance; Kaggle Writeup + public notebook.
Limits: ≤ 2,000 words, < 10 figures/tables.

## Strategy

**Measure the same movement in both places.** Compute a movement measure in Combine drills and the same measure in game tracking. Show (1) it's reliable, (2) the Combine version predicts the game version, (3) it predicts on-field outcomes **beyond** the 40 time, 3-cone and draft slot.

**The hook (from the audit):** over half of prospects have no 3-cone or short-shuttle time, but every one has tracked position drills. Pitch: *recover the agility signal from the drills everyone runs.*

**Refined after research (see [RESEARCH.md](RESEARCH.md)):** *drill-derived agility*. Build change-of-direction/deceleration metrics from position drills, validate them against real 3-cone/shuttle times for players who ran them, show they translate to the same trait in games, and show they predict per-play outcomes beyond draft slot. Lead with WR (separation data); the directions below remain the candidate position groups.

### Candidate directions (prototype all, pick one by Nov 4)

| | Combine side | Game side | Analyzable players* |
|---|---|---|---|
| **A** DL/EDGE burst | acceleration-curve shape in first 0.5 s (40, DL drills) | `player_get_off`, pressure rate | 66 |
| **B1** WR break efficiency | speed retained through cuts (route drills, gauntlet) | same at in-game route breaks → `separation_at_pass_forward` | 62 |
| **B2** DB transition | backpedal-and-transition drills | in-game transition when breaking on the ball | 67 |
| **C** OL mirroring | `PASS_PRO_MIRROR_DRILL` lateral quickness | `pressure_allowed`, `peak_pressure_probability_allowed` | 66 |

\* tracked drill + ≥ 100 regular-season plays with the outcome metric. Current lean: **B1** (separation is recorded on almost every WR route), with **A** as fallback.

### Method
1. Combine: movement measures per attempt; reliability across attempts where they exist.
2. Game: same measure per play → per player-season, with empirical-Bayes shrinkage.
3. Link: outcome ~ combine metric + traditional tests + draft slot + context, random effect per player. Report incremental value with bootstrap CIs.
4. Validate: define on 2023–24 draft classes, confirm on 2025.
5. Pre-register hypotheses (in `notebooks/` before modeling) to avoid testing until something is significant.
6. Deliverables: one-page scouting card; "hidden gems vs. draft slot" table; one tracking animation.

### Traps
- **Selection bias:** high picks get snaps regardless. Use per-play efficiency, control for draft slot.
- **Small n:** ~60–70 players per group → shrinkage, uncertainty intervals, few hypotheses.
- **Game tracking covers only the 510 cohort players**, not all 22. Opponent-relative info must come from `player_play` columns.
- **2025 class has one season** of data.

## Timeline

**Direction locked Nov 24: "Scouts vs. sensors"** (see `OUTLINE.md`, draft in `writeup/WRITEUP.md`).

| Dates | Goal | Status |
|---|---|---|
| Oct 8–21 | Setup, data audit, research | Done |
| Oct 22–Nov 23 | Reliability (nb 02), speed (03), pass rush (04), scouts vs sensors (05–06), player cards, animation | Done |
| **Nov 24–30** | Writeup draft v1 (all sections, numbers verified); list missing figures | Done |
| Dec 1–9 | Build final figures (forest plot, "who sees what" matrix, case-study cards, polished heatmap); decide on DL scouting tags | Done (draft v3, Amendment 6, tag dataset public) |
| Dec 10–16 | Draft v2; outside readers (football friend, a non-football reader); public Kaggle notebook builds end to end | Readers skipped (unavailable, decided Dec 8); notebook builds end to end. Polish work moves up |
| **Dec 17–20** | **Freeze technical work.** Only fixes after this | |
| Dec 21–30 | Cut to ≤ 2,000 words; accessibility pass on charts; decide on making the GitHub repo public (for commit-hash pre-registration evidence) | |
| Dec 31–Jan 3 | Submit Kaggle Writeup + attached public notebook (**target Jan 3**; hard deadline Jan 6, 23:59 UTC). **Make the GitHub repo public at submission** (decided Nov 25), after the checklist below | |

### Before making the repo public (at submission)

1. Scan the full git history for secrets: no tokens, `kaggle.json`, `access_token` or `.env` in any commit.
2. Confirm no competition data in any commit: nothing under `data/`, no CSV/Parquet. The rules forbid redistribution.
3. Confirm no scouting-report text in any commit. Tags and evidence phrases live only in git-ignored `data/external/`.
4. Check committed notebook outputs show aggregates only, not raw rows.
5. Then switch visibility to public and cite the pre-registration commit hashes in the writeup.

### Public Kaggle notebook (at submission)

- **Do not make `titolee/what-the-sensors-can-t-see` public.** Its version 1 (private test, Nov 25) wrote converted competition data to `/kaggle/working`, and old versions stay in a notebook's history. Instead, push a **fresh notebook with a new slug**, built from the final `kaggle/build_notebook.py`, and attach that one to the Writeup.
- Before publishing, check its "Output check" cell: the output folder must contain figures only.
- Attach the scouting-tag dataset if the host approves (thread 761886); otherwise the notebook shows saved results.
- **Cutoff Dec 14 (decided Nov 26):** if the host hasn't approved publishing the tags by then, submit with the fallback (saved aggregate results). Don't publish the tags without permission.
- **Host approved (found Dec 3):** Tom Bliss replied in 761886: "Everything you said is fine to do." Next: publish `data/external/kaggle_dataset/scout_tags.csv` as a public Kaggle dataset (codes only, keyed by `nfl_id`), once the user OKs it, and attach it to the fresh public notebook.

## Setup

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/kaggle competitions download -c nfl-big-data-bowl-2027 -p data/raw
```
Unzip into `data/raw/`, then `python src/convert_to_parquet.py`. Load everything through `src/data.py`.

**Never commit `data/`.** The data is CC BY-NC and the rules forbid redistribution; `.gitignore` enforces this.

## Data notes (from `notebooks/01_data_audit.ipynb`)
- Raw CSVs use `NA` for missing → handled at conversion.
- `player_play` includes preseason and playoffs → `data.player_play` is regular-season only.
- Drill names were renamed between years (e.g. `PASS_PRO-MIRROR_DRILL`) → normalized in `data.py`.
- Most position drills have one attempt per player; repeat attempts exist for the 40, gauntlets, pass-rush drills, backpedal-45.
- **`a` (acceleration) is unsigned** in both combine and game tracking → compute signed acceleration/braking from smoothed speed.
- The data page's row counts for game tracking are stale (actual: 3.7M / 7.8M / 11.2M rows).

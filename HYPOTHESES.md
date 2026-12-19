# Pre-registered hypotheses

Written Oct 8, 2026, **before** computing any relationship between drill-derived metrics and agility times or game outcomes. The git history of this file is the record. Changes after this point must be added as dated amendments below, never edited in place.

## Rules we hold ourselves to

1. **Blind metric design.** Movement metrics are defined and finalized using drill tracking data only: trajectories, reliability across attempts, distributions. We do not look at 3-cone/shuttle times, draft position or any game outcome while designing them. Definitions are frozen in a dated commit before step 1 is run.
2. **Primary vs exploratory.** Only the hypotheses below are primary. Everything else (other position groups, other drills, other outcomes) is exploratory, reported with Benjamini–Hochberg correction, and labeled as such in the writeup.
3. **Report everything.** Nulls and failed hypotheses go in the writeup or appendix.
4. **Players are the unit.** Bootstrap and cross-validation resample players, not plays or frames.

## Primary hypotheses (WR)

**H1 — Convergent validity.** Among WRs who ran the 3-cone or short shuttle, the drill-derived change-of-direction (COD) composite correlates with agility time (better COD ↔ faster time), |r| ≥ 0.4 point estimate with a 95% bootstrap CI excluding 0.

**H1b — Not just speed.** The COD composite is more strongly related to agility time than the 40-yard dash is, i.e. it adds information beyond linear speed (partial correlation controlling for 40 time, CI excluding 0).

**H2 — Translation.** The drill COD composite correlates positively with the same cut metrics measured at in-game route breaks (shrunk per-player estimates), CI excluding 0.

**H3 — Outcome value.** In a play-level mixed model of `separation_at_pass_forward` (route, depth and coverage as context; player random effect), adding the drill COD composite to a baseline of log(draft pick), weight and 40 time improves out-of-sample fit under leave-one-draft-class-out cross-validation.

## Planned metric family (definitions to be frozen before testing)

Computed at each detected cut in WR route drills, from smoothed x/y (not the provided `a`, which is unsigned):
- entry speed
- peak braking (signed deceleration)
- speed retained through the cut (minimum speed ÷ entry speed)
- time to re-reach 90% of entry speed
- cut angle (so retention can be compared at equal angles)

The COD composite is a pre-specified combination of these, fixed before H1 is tested.

## Amendments

### Amendment 1 — Oct 8, 2026: retire agility hypotheses, pre-register speed translation

**Status: FINAL. Committed before running any S0–S2 test.**

**Why.** Notebook 02 tested the reliability of drill-derived change-of-direction (COD) metrics *before* any hypothesis test. None reached usable reliability:

- WR route-drill cut metrics: 1–5% of variance is the player.
- DB backpedal "reliability" was a drill-format artifact.
- WR gauntlet braking was driven by turn angle (~0.3 at equal angle).

The physical reason: within a position, differences in short-area quickness are smaller than one 0.1 s frame. **H1, H1b, H2 and H3 are retired untested.** At no point were agility times, draft position or game outcomes examined. The reliability results are reported in the writeup as a finding.

**What we know going in** (all from Combine tracking and body measurements only, no game data):

- 40 top speed is highly reliable (r = 0.99) and behaves like athleticism (relates to weight and jumps).
- WR gauntlet top speed is a stable personal trait: 62% of variance is the player, 1% is the group/session, and there is no line-order or direction effect. Yet it is **unrelated** to 40 top speed (r = 0.02), weight, height or jumps.
- Open question: is gauntlet speed "football speed" (a distinct, game-relevant trait) or personal effort/style in a non-maximal drill?
- **Outside research** (Oct 8): public NGS numbers also show essentially no link between gauntlet mph and 40 time (9 published pairs, r ≈ +0.15, range-restricted), so our data matches reality. Observers note that receivers vary in effort and that many slow down to secure catches. That suggests gauntlet speed may partly reflect ball-skill confidence or effort rather than athletic speed. The test below discriminates between these readings.
- In our recordings, 84% of gauntlet reps reach top speed while crossing the field (catching phase), before the final turn upfield; only ~9 yards after the turn are recorded.

**New primary hypotheses (WR):**

- **S0 — Anchor.** In-game top speed correlates with 40 top speed (95% bootstrap CI excluding 0). This is a sanity check: if it fails, the game-side measure is suspect.
- **S1 — Football speed.** Gauntlet top speed predicts in-game top speed *beyond* 40 top speed (partial correlation controlling for 40 top speed, CI excluding 0).
- **S2 — Outcome.** In a play-level mixed model of `separation_at_pass_forward` (route, pass length and coverage as context; player random effect), adding gauntlet top speed to a baseline of log(draft pick), weight and 40 top speed improves leave-one-draft-class-out fit.

**Frozen metric definitions:**

- *40 top speed:* the player's maximum provided `s` across 40-yard reps.
- *Gauntlet top speed:* mean over the player's WR gauntlet reps of each rep's max `s` **during the crossing phase**, i.e. before the first frame whose smoothed heading is > 45° off the crossing direction (the turn upfield). This is "speed while catching".
- *In-game top speed:* per regular-season play where the player ran a route (`route_ran` not null), take max `s` from `ball_snap` to the end of the play, ignoring frames with `s` > 12 yd/s (24.5 mph, above any recorded NFL speed; treated as sensor spikes). The player's value is the mean of the top third of those per-play maxima (Statcast Sprint Speed style), requiring ≥ 50 routes. Robustness check: the 95th percentile of per-play maxima.
- The in-game top speed measure must show split-half reliability ≥ 0.7 (Spearman–Brown corrected, random splits of plays) **before** S0–S2 are tested. It is designed using game tracking only, without looking at separation or any Combine data.

**Secondary (exploratory, BH-corrected):** route-drill top speed in place of gauntlet; TE and DB gauntlet versions.

**How results will be interpreted (decided in advance):**

| S0 | S1 | S2 | Interpretation |
|---|---|---|---|
| pass | pass | any | Gauntlet speed carries game-relevant speed beyond the 40 ("football speed") |
| pass | fail | pass | Gauntlet speed relates to separation through something other than speed (e.g. ball-skill confidence, route craft). Exploratory; needs follow-up |
| pass | fail | fail | Gauntlet speed is drill effort/style, not a game trait. Writeup leans on the reliability map and 40 → game speed translation |
| fail | — | — | Game-side measure is suspect; investigate before interpreting anything |

**Statistics:** n ≈ 60–70 WRs. Correlations with 95% bootstrap CIs (resampling players, 5,000 draws). With this n, only |r| ≳ 0.35 is reliably detectable; we report intervals, not just pass/fail.

#### Results — Oct 8, 2026 (`notebooks/03_speed_translation.ipynb`)

| | Result | Verdict |
|---|---|---|
| S0 | r(40 top speed, in-game top speed) = 0.57, 95% CI [0.42, 0.70], n = 62 | **Pass** |
| S1 | partial r(gauntlet, in-game top speed \| 40) = 0.15, CI [−0.13, 0.42] | Fail |
| S2 | Leave-one-class-out RMSE change +0.0001 yd; gauntlet coefficient +0.02 yd/SD, CI [−0.03, 0.07] | Fail |

**Interpretation (row 3 of the table above):** gauntlet speed reflects drill effort or style, not a game trait.

**Estimation deviation (logged, does not change any hypothesis).** With player-level predictors added, the separation mixed model's player variance collapsed to zero (separation is ~1.5% player-attributable after context). That made its standard errors meaningless and its predictions numerically unstable. With zero player variance a mixed model reduces to OLS, so coefficient intervals use OLS with player-clustered SEs, and the leave-one-class-out predictions use OLS fixed effects (as for any unseen player).

### Amendment 2 — Oct 8, 2026: pass-rusher burst

**Status: FINAL. Committed before running any D0–D2 test.** Alignment adjustment uses listed position (decided Oct 8, pending football input in FRIEND_QUESTIONS.md #12); per-snap alignment is a robustness check.

**Groundwork so far** (Combine tracking and game tracking examined separately; no Combine-to-game relationship looked at):

- *Combine side.* Fitting the sprint model v(t) = vmax·(1 − e^(−(t − t0)/τ)) to each 40 rep, with vmax fixed to the rep's measured top speed and the start time t0 fitted, solves the ambiguous-start problem.
  - The fitted 10-yd split agrees with the official 10-yd split at r = 0.73 for DL (0.51 OL, ~0.0–0.25 for skill positions).
  - Rep-to-rep reliability of τ is 0.55 for DL (≈ 0.71 averaged over two reps), vs 0.11–0.29 for skill positions. For skill players, acceleration differences are smaller than 10 Hz tracking resolves.
- *Game side.* For 69 rushers with ≥ 100 regular-season pass-rush snaps, in-game get-off (`player_get_off`, player median) has split-half reliability 0.96. Tracking-based yards covered in the first second after the snap has 0.95. Get-off differs by listed position (median OLB 0.91 s, DE 0.94, DT 1.03, NT 1.10), so alignment must be adjusted for.

**Primary hypotheses (DE, DT, NT, OLB):**

- **D0 — Stopwatch anchor.** The official 10-yd split correlates with position-adjusted in-game get-off. This tests the "10-yard split predicts pass rush" folklore at the level of the movement itself.
- **D1 — Tracking adds.** Tracked 40 burst (τ) predicts position-adjusted in-game get-off beyond the official 10-yd split and weight (partial r, CI excluding 0).
- **D2 — Outcome.** Tracked 40 burst predicts pass-rush pressure rate (shrunk, per rush snap) beyond draft slot, weight and the official 10-yd split.

**Frozen definitions:**

- *τ (Combine burst):* fit on 40-rep frames up to 90% of the rep's top speed, vmax fixed to that top speed. Player value = mean over reps.
- *In-game get-off:* player median of `player_get_off` over all regular-season snaps where it is recorded (run and pass plays), ≥ 100 snaps. Position-adjusted = player median minus the median of all qualifying players at his listed position (DE, DT, NT, OLB).
- *Robustness (not primary):* per-snap alignment adjustment, i.e. subtract the league median for that snap's `lined_up_position` (EDGE vs INTERIOR_LINE) before taking the player median.
- *Pressure rate:* on regular-season pass plays (`pass_result` not null) with `player_get_off` recorded, pressure = `time_to_pressure` not null OR `time_to_qb_hurry` not null OR `sack` > 0 (≈ 10.5% of snaps). Player rate shrunk with beta-binomial empirical Bayes (prior fit by maximum likelihood on all qualifying rushers).
- *Combine baseline:* official `ten_yd_split`; weight = `combine_weight`; draft slot = log(overall pick), undrafted = 260 with an indicator.

**Statistics:** partial correlations (position-adjusted outcomes; predictors as listed) with 95% bootstrap CIs, resampling players, 5,000 draws. D2 additionally by OLS of shrunk pressure rate on the predictors with HC3 standard errors. Expected n ≈ 50–60 rushers with both a tracked 40 and ≥ 100 snaps; only |r| ≳ 0.35–0.4 reliably detectable.

**Interpretation decided in advance:** D0 pass + D1 fail → the stopwatch already captures what tracking sees. D1 pass → tracking adds burst information beyond the stopwatch. D2 pass → that burst matters for rushing the passer. D0 fail → in-game get-off isn't driven by straight-line burst (e.g. it's anticipation or technique), itself a notable finding.

#### Results — Oct 8, 2026 (`notebooks/04_pass_rush_burst.ipynb`)

| | Result (n = 53) | Verdict |
|---|---|---|
| D0 | Official 10-yd split ↔ get-off adjusted by listed position: r = 0.23, 95% CI [−0.01, 0.45] | Fail (narrowly) |
| D1 | τ beyond 10-yd split and weight: partial r = 0.04, CI [−0.29, 0.31] | Fail |
| D2 | τ ↔ pressure rate beyond pick, weight, 10-yd split: partial r = −0.12, CI [−0.36, 0.15] | Fail |

**Robustness:** with per-snap alignment adjustment, D0 = 0.36, CI [0.11, 0.59]; D1 = 0.03. **Exploratory:** in-game get-off ↔ pressure rate r = −0.36, CI [−0.55, −0.16].

**Interpretation:** the stopwatch 10-yd split has a modest link to in-game get-off once alignment is handled properly; tracked burst adds nothing beyond it, and Combine burst doesn't predict pressure. In-game get-off itself does predict pressure.

### Amendment 3 — Oct 8, 2026: scouts vs sensors (WR)

**Status: FINAL. Committed before any scouting tag was joined to tracking, Combine results, draft position or game data.**

**Why.** Notebooks 02–03 showed what 10 Hz tracking can measure for receivers: top speed (reliably), but not burst or change of direction. Scouts write about all three. This tests what each source sees, and what each misses.

**Data.** Pre-draft scouting reports from Pro Football Network (robots.txt allows `Claude-User`), one rater per player (author recorded). Movement statements are tagged with a fixed codebook: `top_speed`, `burst`, `cod_agility`, `route_sharpness`, `body_control`, `play_strength`, `yac_elusiveness`, each with polarity +1 / 0 / −1. A 20-WR pilot (2023 class) was tagged blind to all player data. Only trait tags and ≤ 10-word evidence phrases are stored; full report text is not kept in the repo. Known caveat: some reports quote Combine numbers, so scout "speed" partly echoes the stopwatch; K2 and K3 control for the 40.

**Frozen scores:**

- *Trait score:* for each player and trait, the mean polarity of that trait's tags (range −1 to +1); missing if no tag.
- *Scout agility score:* mean of the available `cod_agility` and `route_sharpness` trait scores (at least one required).
- *Separation (player level):* fit an OLS context model `separation_at_pass_forward ~ C(route_ran) + pass_length + C(team_coverage_man_zone)` on all regular-season WR routes. The player's value is his mean residual, requiring ≥ 50 routes.
- *Tracked 40 top speed* and *in-game top speed:* as defined in Amendment 1.

**Primary hypotheses (WR, all three draft classes):**

- **K1 — Anchor.** The scout `top_speed` score correlates positively with tracked 40 top speed.
- **K2 — Scouts beyond the stopwatch.** The scout `top_speed` score predicts in-game top speed beyond tracked 40 top speed (partial r).
- **K3 — The sensors' blind spot.** The scout agility score predicts player-level separation, controlling for weight and tracked 40 top speed (partial r). Every tracking measure of agility failed this in notebooks 02–03.
  - **K3b (secondary):** the same, also controlling for log draft pick (UDFA = 260 + indicator), i.e. beyond what teams already priced in.

**Statistics.** Partial Pearson correlations with 95% bootstrap CIs (players resampled, 5,000 draws); Spearman as robustness. Expected n ≈ 45–60 WRs, so only |r| ≳ 0.3–0.4 is reliably detectable. **Robustness:** restrict to the single most common rater (Ian Cummings) to rule out rater style.

**Tagging quality check (before testing).** A second, independent tagging pass on 10 random players. Report percentage agreement on trait presence and polarity. If agreement on `top_speed` / `cod_agility` / `route_sharpness` polarity is below 70%, revise the codebook and re-tag *before* any hypothesis test.

#### Tagging quality check — Oct 8, 2026 (before any hypothesis test)

An independent second coder re-tagged 10 random pilot reports from the URLs and codebook alone, without seeing the first coder's tags. The second coder tagged one row per trait per report (0 for mixed), the first coder per sentence. Per-player trait scores (mean polarity) are comparable either way.

| Trait | Sign agreement (gate: ≥ 70%) | Score r | Opposite-sign cases |
|---|---|---|---|
| top_speed | 80% (n = 10) | 0.81 | 0 |
| cod_agility | 88% (n = 8) | 0.98 | 0 |
| route_sharpness | 78% (n = 9) | 0.86 | 0 |

**Gate passed.** All disagreements are positive vs mixed, never opposite verdicts. `play_strength` agrees poorly (44% sign agreement); it isn't used in any primary hypothesis.

#### Results — Oct 14, 2026 (`notebooks/05_scouts_vs_sensors.ipynb`)

Scouting reports found for 78 of 106 WRs (2023: 38, 2024: 27, 2025: 13; PFN wrote full reports only for top 2025 WRs).

| | Result | Verdict |
|---|---|---|
| K1 | r(scout speed, 40 top speed) = 0.52, 95% CI [0.35, 0.67], n = 66 | **Pass** |
| K2 | partial r(scout speed, in-game top speed \| 40) = 0.25, CI [−0.00, 0.50], n = 51 | Fail (CI lower bound at zero) |
| K3 | partial r(scout agility, separation \| weight, 40) = 0.08, CI [−0.15, 0.30], n = 49 | Fail |
| K3b | + draft slot: 0.10, CI [−0.17, 0.31] | Fail |

**Robustness, single rater (Cummings):** K1 0.68 [0.48, 0.83]; K2 0.32 [0.05, 0.57]; K3 ≈ 0. Spearman agrees.

**Interpretation:**
- Scouts' speed judgments track the sensors.
- Scouts *may* see some in-game speed beyond the 40 (suggestive, not established).
- Neither scouts nor sensors anticipate rookie separation. Exploratory: no scouting trait predicts it.

### Amendment 4 — Oct 14, 2026: do scouts' speed notes see game speed the 40 misses? (fresh test on DBs)

**Status: FINAL. Committed before any DB scouting report was tagged or joined to data.**

**Why.** K2 (WR) was borderline: scouts' speed judgments predicted in-game top speed beyond the 40 at partial r = 0.25 [−0.00, 0.50]. Exploratory follow-ups on the same WRs (not confirmatory):

- Part of the signal is role: receivers scouts call fast run more vertical routes (r = 0.30). Controlling for route mix and slot share gives 0.19 [−0.08, 0.45].
- On vertical routes only (GO/POST/CORNER/WHEEL, where everyone has the chance to reach top speed), it holds: 0.26 [0.02, 0.48].
- The signal appeared concentrated in *negative* speed notes ("lacks long speed"): such WRs ran −0.19 mph vs. their 40-based prediction.

Because these patterns were found by looking at WR data, they're tested here on players not yet examined: **defensive backs** (CB, FS, SS, DB).

**Data.** Pro Football Network pre-draft reports, same procedure as Amendment 3: tagging blind to all player data, tags and ≤ 10-word evidence only, one rater per player. DB codebook:

- `top_speed`: long speed, recovery speed, can carry vertical routes, "lacks top-end speed", can be beaten deep for lack of speed
- `burst`: closing burst, click-and-close, explosiveness, acceleration
- `cod_agility`: hip fluidity, flipping hips, transitions out of the backpedal, change of direction, "stiff", "tight-hipped"
- `backpedal`: quality of the pedal, staying low, weight distribution
- `play_strength`: physicality in press, tackling strength, taking on blocks

Only `top_speed` is used in the primary hypotheses.

**Frozen measures:**

- *Scout speed score:* mean polarity of the `top_speed` tags (−1 to +1).
- *Tracked 40 top speed:* the player's max provided `s` across 40-yard reps.
- *Deep-coverage top speed (primary game measure):* regular-season plays where the player has a `coverage_assignment` and `pass_length` ≥ 15 yards. Per play, max `s` from `ball_snap` onward (frames with `s` > 12 yd/s dropped). Player value = mean of the top third of per-play maxima, ≥ 20 such plays. Deep throws are where a DB has to run flat out, so opportunity is roughly equal.
- *Secondary game measure:* the same over all coverage snaps (≥ 50).
- *Game-speed residual:* residual of deep-coverage top speed regressed on 40 top speed (OLS across qualifying DBs), in mph.

**Primary hypotheses (DB):**

- **V1 — Replication.** Scout speed score predicts deep-coverage top speed beyond 40 top speed: partial r > 0, 95% bootstrap CI excluding 0.
- **V2 — Negative notes.** DBs with a negative scout speed score (< 0) have a lower mean game-speed residual than DBs with a score ≥ 0. Difference in means, 95% bootstrap CI excluding 0.

**Statistics.** Players resampled, 5,000 draws; Spearman as robustness. Expected n ≈ 40–50, so only |r| ≳ 0.35 is reliably detectable. V2's negative group may be small; report its size, and if it has fewer than 8 players, call V2 underpowered rather than failed.

**Tagging quality gate.** An independent second coder re-tags 10 random DB reports. `top_speed` sign agreement must be ≥ 70% before testing.

**Exploratory, after the primary tests:** pooled WR + DB analysis; position-specific differences (CB vs S).

#### Amendment 4 tagging gate — Oct 14, 2026: FAILED, codebook revised before any test

The second coder (10 random DB reports) agreed with the first on `top_speed` sign in only 44% of players (gate: ≥ 70%). Score correlation was 0.87; other traits passed at 70–100%. Both coders found the same core statements. The disagreements came from:

1. "range" counted as speed by one coder only;
2. "foot speed" counted as top speed by one coder only;
3. one coder re-tagging the same claim each time a summary restated it.

Many DB speed scores sit at exactly 0 ("good but not elite"), so a single extra tag flips the sign.

**Revised `top_speed` rules (DB), applied by re-tagging `top_speed` for ALL DBs before any test:**

- Tag only statements explicitly about straight-line, long or recovery **speed**. "Range", "flies around", "downhill" and "instincts" alone are not speed.
- "Foot speed", "quick feet" and short-area quickness are `burst`, not `top_speed`.
- Tag each distinct claim **once** per report. Summary restatements of a claim already tagged are not re-tagged.
- "Very good / enough speed but not elite" = 0. "Lacks elite speed" with no positive counterpart = −1. "Has the speed to carry verticals" = +1.

**New gate:** a second coder applies the revised rules to a **new** random 10 DB reports (not the first sample). Sign agreement on `top_speed` must be ≥ 70%. V1/V2 remain untested until it passes. WR tags (gate passed under Amendment 3) are unchanged.

#### Amendment 4 re-tag gate — Oct 14, 2026: PASSED

Under the revised rules, `top_speed` was re-tagged for all 69 found DB reports (56 with a speed statement). An independent coder tagged a new random 10. Agreement: presence 100%, sign agreement 75% (6 of 8 tagged both; gate ≥ 70%), score r = 0.88, no opposite-sign cases. V1/V2 now run on the re-tagged scores.

#### Results — Oct 14, 2026 (`notebooks/06_db_scout_speed.ipynb`)

| | Result | Verdict |
|---|---|---|
| V1 | partial r(scout speed, deep-coverage top speed \| 40) = 0.26, 95% CI [−0.13, 0.58], n = 35 | Fail |
| V2 | negative-note DBs vs rest: −0.33 mph, CI [−0.91, 0.25] (12 vs 23) | Fail |
| Secondary | all-coverage top speed: 0.36 [0.03, 0.64], n = 37 | CI excludes 0 |
| Exploratory (listed above) | pooled WR (deep routes, n = 51) + DB (n = 35): r = 0.26 [0.04, 0.45], p = 0.02, Q = 0.00 | Suggestive |

**Interpretation:** the confirmatory DB tests don't pass on their own (small n, measure reliability 0.63). Two independent position groups give the same estimate, and the exploratory pooled analysis clears zero. Scouts' speed judgments carry a small amount of game-speed information beyond the stopwatch: **suggestive, not confirmed.** The "negative notes carry the signal" asymmetry isn't supported for DBs: positive-note DBs run +0.13 mph and negative-note DBs −0.22 mph vs. their 40-based prediction.

### Amendment 5 — Nov 25, 2026: scouts vs sensors for pass rushers (get-off)

**Status: FINAL. Committed before any DL scouting report was tagged or joined to data.**

**Why.** It fills the pass-rush row of the writeup's trust guide. For pass rushers we already know (Amendment 2, notebook 04):

- In-game get-off is highly reliable (split-half 0.96).
- In-game get-off predicts pressure rate (r = −0.36, exploratory).
- The official 10-yd split relates to alignment-adjusted get-off modestly (r = 0.36).
- Tracked burst adds nothing beyond the 10-yd split.

The open question: do scouts see get-off beyond the stopwatch?

**Sample.** `players.nfl_position` in DE, DT, NT, OLB (as in Amendment 2), ≥ 100 regular-season snaps with `player_get_off`.

**Data.** Pro Football Network pre-draft reports, same procedure as Amendments 3–4: tagging blind to all player data, one rater per player, tags and ≤ 10-word evidence only. DL codebook:

- `get_off`: first step, explosiveness off the snap, snap anticipation/timing, "slow off the ball", "late off the snap"
- `bend`: flexibility around the edge, ankle flexion, dipping/flattening to the QB, "stiff around the corner"
- `pursuit_speed`: range, chase speed, closing speed to the ball carrier or QB, long speed
- `hand_use`: hand technique, counters, swipes, rip/swim, "no plan as a rusher"
- `play_strength`: power, bull rush, anchoring against the run, shedding blocks

Only `get_off` is used in the primary hypotheses.

**Frozen measures:**

- *Scout get-off score:* mean polarity of `get_off` tags.
- *In-game get-off, primary:* player median of `player_get_off`, alignment-adjusted per snap (subtract the league median for that snap's `lined_up_position`) before taking the median.
  - Amendment 2 showed the per-snap adjustment captures alignment better than listed position (0.36 vs 0.23 for the stopwatch link). This choice is about measuring get-off, not about scouts, and is fixed before any scouting data is seen.
  - Robustness: listed-position adjustment.
- *Pressure rate:* as Amendment 2 (pass plays; pressure = `time_to_pressure`, `time_to_qb_hurry` or `sack`), beta-binomial shrunk.

**Primary hypotheses (DL):**

- **G1 — Anchor.** The scout get-off score correlates with in-game get-off (better scout grade ↔ faster get-off, so negative r with get-off time).
- **G2 — Beyond the stopwatch.** The scout get-off score predicts in-game get-off beyond the official 10-yd split and weight (partial r, CI excluding 0).
- **G3 — Outcome.** The scout get-off score predicts pressure rate beyond log draft pick (UDFA = 260 + indicator), weight and the official 10-yd split.

**Statistics.** Players resampled, 5,000 bootstrap draws, 95% CIs; Spearman as robustness. Expected n ≈ 35–50, so only |r| ≳ 0.35–0.4 is reliably detectable; we report intervals. If fewer than 25 players have both a `get_off` tag and the game measure, report as underpowered rather than as a test.

**Tagging gate.** An independent second coder tags 10 random DL reports. Sign agreement on `get_off` must be ≥ 70% before testing, with the same revise-and-retag procedure as Amendment 4 if it fails.

#### Amendment 5 tagging gate — Nov 25, 2026: PASSED

DL reports found for 71 of 118 rushers (2023: 37, 2024: 21, 2025: 13); 57 have a `get_off` tag. An independent coder tagged `get_off` in 10 random reports: presence agreement 100%, sign agreement 100% (8 of 8 tagged by both), score r = 1.00.

#### Results — Nov 25, 2026 (`notebooks/07_dl_scout_getoff.ipynb`)

| | Result | Verdict |
|---|---|---|
| G1 | r(scout get-off, alignment-adjusted get-off) = −0.04, 95% CI [−0.34, 0.31], n = 41 | Fail |
| G2 | partial r beyond 10-yd split and weight = −0.18 [−0.54, 0.29], n = 31 | Fail |
| G3 | partial r with pressure rate beyond pick, weight, 10-yd split = −0.02 [−0.47, 0.41], n = 31 | Fail |

**Robustness:** listed-position adjustment −0.04; single rater −0.05; Spearman agrees.

**Interpretation:** scouts' get-off grades don't track in-game get-off. They're nearly all positive (33 of 57 maximal, 3 negative), so they barely separate players.

**Exploratory, not used:** `bend` shows an inverse partial correlation with pressure (−0.44); treated as likely noise (post hoc, appears only with controls, no football explanation).

#### Correction — Nov 25, 2026 (separation player share)

Notebooks 03 and 05 described separation as "~1.5% player-attributable per route", from a mixed model that hits a zero-variance boundary on some samples (on the full WR sample it returns 0%). A stable one-way random-effects ANOVA estimator on the context residuals gives **1.1% per route** (identical across the all-WR, ≥ 50-route and notebook-03 samples), with a player's season average still **reliable at 0.81–0.84**. No hypothesis or verdict changes. The writeup uses the ANOVA figures (`src/analysis.py::separation_player_share`).

#### Writeup v3 additions — Dec 3, 2026 (descriptive and exploratory; no verdict changes)

These were requested by an internal review of draft v2. They were run after all confirmatory tests, so none of them is pre-registered.

- **Coder agreement as Cohen's κ** (sign of per-player trait score, players tagged by both coders, 10 reports per group):
  - WR: `top_speed` 0.64, `cod_agility` 0.71, `route_sharpness` 0.61.
  - DB re-tag: `top_speed` 0.57.
  - DL: `get_off` 1.00 (8 of 8).
- **Draft-slot robustness for scout speed → deep game speed | 40** (adding log pick and UDFA):
  - WR deep 0.23, n = 51.
  - DB 0.37, n = 35.
  - Pooled 0.29, 95% CI [0.07, 0.48].
  - Unchanged in direction and size. Exploratory.
- **Effect size in mph:** on deep plays, game speed minus the 40's prediction averages about 0.3 mph higher for players scouts called fast than for those they called slow (WR 0.28, DB 0.35).
- **In-season reliability by Spearman–Brown, from per-snap ICCs:**
  - Alignment-adjusted get-off: ICC 0.049 per pass-rush snap, so about 45 snaps for 0.7 and about 80 for 0.8.
  - Separation residual: ICC 0.0113 per route, so about 200 routes for 0.7 and about 350 for 0.8.

---

## Amendment 6 — Team context (Dec 3, 2026)

**Status: FINAL. Committed before any team-season analysis was run.** No team-level quantity has been computed or looked at. The sample counts below are the only team-level numbers seen.

**Why.** The writeup says a receiver's separation average is stable (reliability 0.8), "though part of that may be team and quarterback, which we didn't control." The user asked what changes if we account for the team and coaches a player lands with. The data has each play's `team_abbr` and `season`, but no coach or quarterback identifier for most plays. So the unit is the **team-season**: coaching staff, quarterback and scheme together. We can't separate the coach from the quarterback or the scheme.

**Identification.** Teammates make it possible to separate the player from the team.
- WR: 71 receivers with ≥ 30 separation routes in some team-season. 37 team-seasons have two or more of them, and 5 receivers changed teams.
- DL: 84 rushers with ≥ 30 get-off snaps in some team-season. 40 team-seasons have two or more of them, and 7 rushers changed teams.

### Questions and method

**T1 — Separation: player or team-season?**
- *Data:* per-route context residuals, defined exactly as in `separation_player_share` (separation regressed on route, pass length and man/zone). WRs only, player-team-seasons with ≥ 30 routes.
- *Model:* crossed random effects, residual ~ (1 | player) + (1 | team-season), fitted by REML (statsmodels MixedLM with variance components).
- *Primary quantity:* team share = var(team-season) / (var(team-season) + var(player)). This is the part of the stable, non-noise separation level that belongs to where the receiver plays.
- *Uncertainty:* cluster bootstrap resampling team-seasons, 200 draws, percentile 95% CI.
- *Also reported:* the reliability of a receiver's season average once team-season is removed, using the player variance alone and the same mean route count as before.

**T2 — Get-off: player or team-season?** Same model and quantities, applied to per-snap alignment-adjusted get-off, which is `player_get_off` minus the league median for that snap's `lined_up_position`, as in `rusher_table`. Positions DE/DT/NT/OLB, player-team-seasons with ≥ 30 snaps.

**T3 — Robustness of the scouting and stopwatch results to team context.** For each outcome we take the team-season effects (BLUPs) from a crossed model. A player's *team context* is the mean of his team-season effects, weighted by his plays. Each test is then re-run with team context as an extra control:
- WR deep speed: per-play top speed on GO/POST/CORNER/WHEEL routes, with its own crossed model. Re-run the WR deep-route partial r.
- DB deep speed: per-play top speed in coverage on throws ≥ 15 yards, with its own crossed model. Re-run V1.
- Re-pool WR deep + DB.
- Separation: re-run K3, using team context from the T1 model.
- Get-off: re-run G1 and D0 (robustness version), using team context from the T2 model.

All controls and samples are otherwise unchanged. CIs use the same 5,000-draw player bootstrap.

### What each outcome changes in the writeup (decided now)

For T1 and T2:
- **"Mostly team":** team share ≥ 0.5 and CI lower bound ≥ 0.25. We say the in-game level mostly reflects where the player landed. The trust guide says to judge it against teammates.
- **"Mostly player":** team share ≤ 0.25 and CI upper bound < 0.5. We drop the team/QB caveat and say the level is the player's own.
- **Anything else:** we say both contribute and the data can't apportion them precisely, and give the estimate.

For T3:
- If any r moves by more than 0.10 with team context, the writeup reports the team-adjusted value next to the original.
- Otherwise the writeup adds one sentence: the results are unchanged with team-season context.

**Expectations (not tests):** a substantial team share for separation, from quarterback and scheme. Small team shares for top speed and get-off.

**Status:** exploratory. These are new analyses requested after the confirmatory tests. They can qualify the existing results, but they don't create new confirmatory claims.

#### Amendment 6 deviation — Dec 3, 2026 (logged before the replacement was run)

**The pre-registered CI method failed, and so did one implementation step.**

- **Cluster bootstrap over team-seasons (200 draws).** It gave unusable intervals:
  - T1: team share 0.17, CI [0.01, 0.98].
  - T2: team share 0.32, CI [0.05, 0.31], which excludes its own point estimate.
  
  The cause: resampling a team-season copies its players' plays, and a crossed model reads the copies as perfectly consistent player behavior. So the bootstrap distribution is biased and unstable. This is a known problem for bootstrapping crossed random-effects designs.
- **The first T3 run was invalid.** The team-season BLUP labels were parsed with a trailing `]`, so every player's team context was 0 and the "unchanged" results meant nothing. That run is discarded.

**Replacement (fixed now, before running):**
- **CIs for T1/T2:** a parametric bootstrap from the fitted model, 1,000 draws.
  - Simulate cell means for the real design: player-team-season cells, with the observed play counts and the fitted player, team-season and residual variances.
  - Refit each draw and report the percentile 95% CI of the team share.
  - Fitting uses REML on player-team-season cell means, with the residual variance fixed at the pooled within-cell estimate. That model must reproduce the MixedLM point estimates; if it differs by more than 0.02 in team share, we report MixedLM and say so.
- **T3:** re-run with the parsing fixed. Everything else is as pre-registered.
- **Decision rules:** unchanged.

#### Amendment 6 results — Dec 4, 2026 (`src/team_context.py`)

The parametric bootstrap used 1,000 draws. The cell-means REML reproduces the MixedLM team shares to within 0.001 (0.166 vs 0.166; 0.324 vs 0.324).

| | Result | Verdict (pre-registered rule) |
|---|---|---|
| T1 separation | team share 0.17, 95% CI [0.03, 0.35]; 71 WRs, 77 team-seasons, 30,281 routes. Player-only reliability of a receiver's average: 0.85 | **Mostly player** |
| T2 get-off | team share 0.32 [0.19, 0.49]; 84 rushers, 76 team-seasons, 32,892 snaps. Player-only reliability: 0.95 | **Both contribute** (neither rule met) |

**T3** adds team context as an extra control and compares each r with the original:

| Test | With team context | Original | Change |
|---|---|---|---|
| WR deep | 0.25 [−0.01, 0.49] | 0.26 | −0.01 |
| V1 (DB) | 0.23 [−0.13, 0.54] | 0.26 | −0.03 |
| WR deep + DB pooled | 0.24 [0.02, 0.44] | 0.26 | −0.02 |
| K3 | 0.03 [−0.24, 0.24] | 0.08 | −0.05 |
| G1 | −0.11 [−0.43, 0.24] | −0.04 | −0.07 |
| D0 robustness | 0.31 [0.07, 0.54] | 0.36 | −0.05 |

All changes are ≤ 0.10, so the writeup adds one sentence.

**Interpretation:** a receiver's stable separation level is mostly his own. Comparing teammates and the few players who changed teams, the team-season (coaching staff, quarterback, scheme) accounts for about a sixth of it. That drops the writeup's "may be team and quarterback" caveat. About a third of a rusher's get-off level goes with his team-season, plausibly the front's alignment and snap-timing coaching, so in-season comparisons are fairer within a team.

**Caveats:**
- Route, depth and coverage were already adjusted for in the separation residual, so some scheme effect was removed before this split.
- The team-season can't distinguish the coach from the quarterback.

## Amendment 7 — Do in-game traits and the 40 connect to production? (Dec 8, 2026)

**Status: FINAL. Committed before any production quantity was computed.** No receiving yards, yards per route or EPA have been computed for any player. The only numbers seen are sample counts: 82 cohort WRs ran routes; 62 have ≥ 100 regular-season routes; 68 have ≥ 50 untargeted routes. Separation is recorded on 24,133 of 28,456 untargeted routes, so it can be measured on plays the receiver wasn't thrown to.

**Why.** A judge-style cold read (Dec 8) found the writeup's main weakness: in-game top speed and separation are intermediate traits, and only get-off → pressure connects to an outcome a team pays for. The competition asks for Combine tracking linked to performance. This amendment tests whether the traits we measure lead to receiving production, and whether the Combine's best measurement (tracked 40 top speed) does directly.

### Outcome

**Yards per route run (YPRR)** for WRs: total `rec_yards` ÷ number of routes (`route_ran` not null), regular season, all seasons 2023–25 pooled per player. Players with ≥ 100 routes. YPRR is the standard receiving-efficiency rate and doesn't reward volume alone.

### Avoiding built-in overlap

A catch-and-run raises a receiver's top speed and his yards on the same play, and separation on a target is part of why the ball was thrown there. So both traits are measured **on untargeted routes only** (`target` false), and the outcome uses all routes. The trait and the yards then come from different plays.

### Tests

| Test | Trait (x) | Measure | Sign |
|---|---|---|---|
| **P1** | In-game top speed | Top third of per-route max speed on untargeted routes (as `wr_game_speed`, ≥ 50 untargeted routes) | + |
| **P2** | Separation | Player mean of the context residual (route, pass length, man/zone, as in `separation_player_share`) on untargeted routes, ≥ 50 such routes | + |
| **P3** | Tracked 40 top speed (Combine) | `forty_top` | + |

- **Statistic:** Pearson r between x and YPRR. 95% CI from the same 5,000-draw players bootstrap (seed 2027).
- **Pass:** CI lower bound > 0. Each test is judged alone. If a conclusion would change under a Holm correction for three tests, we say so.
- **Robustness (reported, not the verdict):** the same r with log draft slot held fixed (undrafted = pick 260, plus an undrafted indicator), since better-drafted players may get better quarterbacks and roles.
- **Context (descriptive):** the split-half reliability of YPRR (odd vs even `game_id`, Spearman–Brown), which caps how large any correlation with it can be.
- **Football units:** the slope of YPRR on x (yards per route per mph, or per yard of separation).
- **Secondary, exploratory:** P1 with deep-route top speed (vertical routes, untargeted, ≥ 20) instead of all routes.

### What each outcome changes in the writeup (decided now)

- **P1 passes:** Section 4 gains one sentence giving r and the slope: the 40 measures a speed that shows up in games, and that speed shows up in production. **P1 fails:** we say game speed, though measured well, did not translate into yards per route for these rookies, and the trust guide calls top speed a trait, not a production forecast.
- **P2 passes:** the separation section says separation matters for production, so the blind spot is costly. **P2 fails:** we say so; separation is then a measurable trait without a shown production payoff in rookie seasons.
- **P3:** reported in one sentence either way, as the direct Combine-to-production link.
- Any result goes in the appendix table with its CI.

**Expectations (not tests):** P2 positive and the clearest; P1 small and positive; P3 near zero, because the 40 is a step further from production.

#### Amendment 7 results — Dec 8, 2026 (`src/production.py`)

62 WRs with ≥ 100 routes. YPRR: mean 1.27, SD 0.59. Split-half reliability 0.84, so YPRR is stable enough to correlate with.

| Test | r [95% CI] | With draft slot held fixed | Verdict |
|---|---|---|---|
| P1 in-game top speed (untargeted) → YPRR | **−0.27** [−0.49, −0.00] | −0.29 [−0.52, 0.00] | **Fail** (wrong direction) |
| P2 separation (untargeted) → YPRR | −0.10 [−0.33, 0.17] | −0.02 [−0.28, 0.33] | **Fail** |
| P3 tracked 40 top speed → YPRR (n = 56) | 0.02 [−0.22, 0.25] | −0.06 [−0.28, 0.16] | **Fail** |
| P1 deep (exploratory) | −0.20 [−0.44, 0.04] | −0.23 [−0.45, 0.01] | — |

No test passes, so the Holm check is moot. Slopes: −0.25 YPRR per mph (P1); −0.22 per yard of separation (P2).

**Diagnostics, fixed before running (exploratory; they can't change the verdicts).** The negative P1 could be an artifact of the untargeted-only rule. A receiver's longest, fastest routes are the ones most likely to be thrown to, so the rule may remove more of a productive receiver's fast routes. Route mix is another candidate: slot receivers run shorter routes and catch more. We check:
- **E1:** top speed measured on *all* routes but only up to the moment the pass is thrown (`pass_forward`), which removes run-after-catch speed without selecting on targets → YPRR.
- **E2:** P1 with the receiver's share of vertical routes held fixed.
- **E3:** P1 with targets per route held fixed: is speed related to yards per target rather than to being targeted?

The writeup follows the pre-registered rules for failures. The diagnostics only decide how the failure is explained (artifact vs. real role effect).

#### Amendment 7 diagnostics — Dec 8, 2026 (exploratory)

| Check | r [95% CI] |
|---|---|
| E1 pre-throw top speed (all routes, snap → `pass_forward`) → YPRR | −0.16 [−0.40, 0.11] |
| E1 with vertical-route share held fixed | 0.21 [−0.02, 0.45] |
| E2 P1 with vertical-route share held fixed | 0.09 [−0.15, 0.33] |
| E3 P1 with targets per route held fixed | 0.00 [−0.24, 0.26] |
| Untargeted top speed → targets per route | −0.32 [−0.54, −0.05] |
| Untargeted top speed → yards per target | −0.07 [−0.31, 0.17] |
| Untargeted top speed ↔ vertical-route share | 0.63 [0.45, 0.78] |
| Pre-throw top speed ↔ untargeted top speed | 0.98 |
| Separation → targets per route; → yards per target | −0.06 [−0.30, 0.18]; −0.04 [−0.31, 0.25] |

**Reading:**
- **The untargeted-only rule is not the cause.** The pre-throw measure, which uses every route, agrees with it at r = 0.98 and gives the same sign.
- **The negative P1 is a role effect.** Faster rookies run more vertical routes, and vertical-heavy receivers are thrown to less often per route. With route mix held fixed, speed and YPRR are unrelated (0.09). The effect runs through targets per route, not yards per target.
- **Separation has no production link** in either component.

These diagnostics explain the failure; they don't reverse any verdict.

#### Amendment 7 reviewer checks — Dec 8, 2026 (exploratory; defined before running)

A five-reviewer panel (football, statistics, visualization, editing, fact-checking) raised two threats to how the failed P1 is explained:
- **Survivor selection.** Only receivers with ≥ 100 routes are included, so a slow receiver who still earns snaps may be good at something else (Berkson's paradox).
- **Alignment.** Slot receivers may be both slower and more productive per route, and slot vs. outside isn't the same as route mix.

**Checks, fixed now:**
- **R1:** P1 with Nacua removed (the most influential point), and P1 as a Spearman rank correlation.
- **R2:** P1 with **slot share** held fixed (share of routes with `lined_up_position` = SLOT_WR), and with slot share and vertical-route share both held fixed.
- **R3:** P1 at a lower route threshold (≥ 50 routes) to see whether the sign depends on the selection cut.

None of these change the P1 verdict (fail). They decide the writeup's wording: if R2 removes the link, the writeup names alignment and route mix together as the role. If R1 or R3 flips the sign, the writeup reports P1 as null and drops the "faster meant fewer" framing.

**Reviewer-check results (Dec 8):**

| Check | r [95% CI] |
|---|---|
| R1 P1 without Nacua (n = 61) | −0.20 [−0.44, 0.05] |
| R1 P1, Spearman | −0.21 [−0.43, 0.04] |
| R2 P1, slot share held fixed | −0.25 [−0.48, 0.04] |
| R2 P1, slot + vertical-route share held fixed | 0.12 [−0.12, 0.36] |
| Untargeted top speed ↔ slot share | −0.17 [−0.38, 0.05] |
| Slot share ↔ YPRR | 0.20 [−0.01, 0.41] |
| R3 P1 at ≥ 50 routes (≥ 30 untargeted), n = 68 | −0.20 [−0.43, 0.08] |

**Reading:**
- The sign never flips, so by the pre-set rule the "if anything, faster meant fewer" framing stays. But without Nacua or by ranks the estimate is about −0.2 with an interval touching zero, so the writeup calls it "no positive link, if anything negative", not a firm negative.
- **Alignment isn't the explanation; route mix is.** Holding slot share fixed leaves the link at −0.25, while adding vertical-route share removes it (0.12).
- Lowering the route threshold doesn't change the result, so the ≥ 100-route selection doesn't create it.

## Second-panel checks — Dec 8, 2026 (exploratory; defined before running)

A second five-reviewer panel on writeup v5 raised two points that need numbers:
- **Circularity in "speed predicts deep usage."** In-game top speed is partly produced by running vertical routes, so it can't show that speed causes deep usage.
- **Position confounding in get-off → pressure.** Edge rushers (DE, OLB) and interior rushers (DT, NT) differ on both get-off and pressure rate.

**Checks, fixed now:**
- **C1 — Does the Combine predict deep usage?** Tracked 40 top speed vs. vertical-route share (GO/POST/CORNER/WHEEL) for WRs with ≥ 100 routes (the Amendment 7 sample with a tracked 40). Pearson r, 5,000-draw player bootstrap. Expected positive. Also reported: the same with draft slot held fixed.
- **C2 — Get-off → pressure, position held fixed.** The exploratory get-off (listed-position-adjusted) vs. pressure-rate link from Amendment 2, re-run with an edge/interior indicator held fixed.
- **C2 in football units.** The OLS slope of shrunk pressure rate on get-off: the pressure-rate change per 0.1 s quicker get-off, as percentage points and relative to the mean rate.

**Writeup use, decided now:**
- **C1 positive** (CI excluding zero): the writeup says the 40 predicts deep usage before the draft, and Table 1 can say "expect deep usage".
- **C1 not positive:** the writeup drops "predicts deep usage" and keeps only "speed didn't predict yards".
- **C2:** the writeup reports the position-held-fixed value next to 0.36, whichever way it goes.

**Second-panel check results (Dec 8):**

| Check | r [95% CI] |
|---|---|
| C1 tracked 40 top speed → vertical-route share (WR, n = 56) | **0.29** [0.07, 0.50] |
| C1 with draft slot held fixed | 0.34 [0.11, 0.54] |
| C2 quicker get-off → pressure rate (DL, n = 69), raw | 0.36 [0.15, 0.55] |
| C2 with edge vs. interior held fixed | **0.50** [0.29, 0.66] |

**C2 in football units:** each 0.1 s quicker get-off (about 1.3 SD) goes with +1.5 percentage points of pressure rate, against a mean of 9.4%, so about a sixth more pressure.

**Writeup use (per the rules above):** C1 is positive, so the writeup can say the 40 predicts deep usage before the draft. Position confounding was hiding part of the get-off → pressure link rather than creating it.

## Corrections — Dec 18, 2026 (no new analysis)

Found while re-reading the writeup against this log and the notebooks:
- **Separation and weight.** Drafts up to v7 said nothing before the draft predicts separation. Notebook 03 (October) shows that body weight does: −0.12 yd per SD, CI [−0.17, −0.08]. It was a control in the S2 model and was noted there as exploratory, but it was never carried into this log or the writeup. The writeup now reports it as exploratory.
- **Amendment 7 diagnostics.** Only E1, E2 and E3 were fixed before running. "E1 with vertical-route share held fixed" and the untargeted-speed and separation breakdowns (targets per route, yards per target, vertical-route share, agreement with the pre-throw measure) were added while running them. The writeup appendix and the companion notebook had described all of them as fixed in advance.
- **Figure 8 (draft-week card).** The player was chosen after his NFL results were known, because his 40 and his scouting report disagreed. It is an illustration, not a test.
- **Draft slot and pressure.** Notebook 04 (October) noted, as exploratory, that earlier picks pressure more (−0.011 per log unit of pick, CI [−0.022, −0.001]). Like the weight result, it never reached this log or the writeup; it is now reported as exploratory.
- **The reliability rule.** The writeup said a tracked measure "must repeat" before being linked to games, and that every threshold was pre-registered. Neither was quite true: the 0.7 guide for drill measures was set in notebook 02 rather than committed here, and measures below it (gauntlet speed 0.54, tracked burst, DB deep speed 0.63) were still tested. The wording now describes what was done.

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

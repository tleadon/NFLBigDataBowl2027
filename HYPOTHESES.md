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

*(none yet)*

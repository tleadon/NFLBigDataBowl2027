<!-- DRAFT v3 · Dec 3, 2026 · body ≤ 2,000 words (appendix excluded) · numbers of record = companion notebook output (kaggle/build_notebook.py) · image paths are repo-relative; upload to the Kaggle Writeup at submission -->

# What the Sensors Can't See
### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a receiver from BYU ran the fastest gauntlet of his class, according to Next Gen Stats: top speed while catching passes across the field. He was drafted in the fifth round and broke the NFL rookie records for catches (105) and receiving yards (1,486). A sensor success story, it seems.

It isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of receivers in this data, and his separation at the throw ranks in the **9th**. The trait the sensors loved isn't what made him great. His pre-draft scouting report described a different player: *"near-elite body control in contested situations."* He wins by catching the ball in traffic, not by running away from people.

![Puka Nacua: fastest Combine gauntlet rep (left) beside his 70-yard touchdown vs. Cleveland, 2023 week 13 (right), with live speed traces](../outputs/figures/writeup/fig1_nacua.gif)
*Figure 1. Left: Nacua's gauntlet rep, the fastest in his class. Right: his fastest NFL play (21.3 mph, matching Next Gen Stats). Across all his routes, his game speed sits in the 12th percentile.*

Every prospect now runs the Combine wearing 10 Hz sensors, and the numbers are seductive. We ask a practical question for scouting departments: **for which traits should you trust the tracked number, for which should you trust your scouts, and for which should you trust neither?**

## 2. Why this matters now

The agility tests are disappearing: **over half of the prospects in this data have no official 3-cone or short-shuttle time**, but every one has tracked position drills. If tracking is going to replace the stopwatch, teams need to know what it measures. Teams also have a second source, their scouts' written evaluations, which as far as we can find have never been tested against Combine tracking.

## 3. How we tested it

We combined the competition's Combine tracking (40-yard dash, gauntlet, position drills) and its regular-season tracking and per-play results, the core of every test, with Pro Football Network pre-draft reports for 218 receivers, defensive backs and pass rushers. The data covers the 2023–2025 draft classes through their first one to three NFL seasons.

Every movement statement in a report was coded with a fixed codebook (*top speed*, *burst*, *agility*, *get-off*…) as positive, negative or mixed, without looking at any player data. *"Lacks the elite second gear"* is top speed, negative. A second coder independently re-coded 10 random reports per position group. Agreement on the traits being tested had to reach 70% before any test ran:

- Receivers passed at 78–88% (Cohen's κ 0.61–0.71).
- Pass rushers passed at 100%.
- Defensive backs failed at first (44%), so we tightened the speed rules, re-coded, and passed on a fresh sample (75%, κ 0.57).

Two rules kept us honest:

1. **Reliability first.** Before linking anything to games, we checked that each tracked measure repeats when a player runs the same drill twice in the same year.
2. **Pre-registration.** Every hypothesis, measure and pass/fail threshold was committed to our public repository before its test ran (commit hashes in the appendix). Failed tests are reported alongside passed ones; anything chosen afterwards is labelled exploratory.

## 4. Where the sensors shine: top speed

Tracked top speed in the 40 is essentially perfect. A player's two runs agree at r = 0.99, and the tracked peak matches the official 40 time at r = −0.98. It also **carries into games**: among receivers, tracked 40 top speed predicts in-game top speed at r = 0.57 (95% CI 0.42 to 0.70).

Scouts see speed too. Their speed language agrees with the sensors at r = 0.52 (0.35 to 0.67).

"Football speed" from the sensors doesn't hold up, though. Gauntlet top speed repeats moderately for each receiver (0.54), yet it barely relates to in-game top speed (r = 0.09, Figure 2) and is unrelated to 40 speed (r = 0.01). Holding the 40 fixed, it added no detectable value for predicting game speed (partial r = 0.15, −0.12 to 0.42). Many receivers deliberately slow down in the gauntlet to secure catches. Nacua's gauntlet speed (3rd of the 107 receivers who ran it) reflected how he caught the ball, not how fast he is.

![Two scatter plots: tracked 40 top speed vs in-game top speed (r = 0.57); gauntlet top speed vs in-game top speed (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)
*Figure 2. Receivers with both drills and enough NFL routes (n = 62). Sprint speed carries into games; gauntlet speed doesn't.*

## 5. Where scouts may add something: speed the stopwatch misses

Two receivers can run the same 40 and play at different speeds. Do scouts notice which one plays faster?

**Possibly, a little.** Holding the tracked 40 fixed, our pre-registered receiver test found scouts' speed judgments predicting in-game top speed at partial r = 0.25, just short of excluding zero (−0.01 to 0.50). Part of that is role: receivers scouts call fast run more vertical routes, and controlling for route mix lowers it to 0.19. On deep routes, where everyone can reach top speed, it was 0.26 (0.01 to 0.50), but we chose that cut after seeing the data.

So we pre-registered a replication on players we hadn't examined: defensive backs covering throws of 15+ yards. They gave the same estimate, 0.26, with a wide interval (−0.13 to 0.58, n = 35). Pooling the two deep-play estimates, as planned before the defensive-back data, gives r = 0.26 (0.04 to 0.45), and 0.29 with draft slot also held fixed.

![Forest plot: four estimates of scout speed notes vs game speed beyond the 40, all about r = 0.25; the two pre-registered intervals include zero, the exploratory ones exclude it](../outputs/figures/writeup/fig3_scout_speed_forest.png)
*Figure 3. Every estimate of scouts' speed judgments vs. game top speed beyond the 40, with its pre-registration status (95% CIs).*

We call it **suggestive, not proven**: neither pre-registered test passed, and the receiver half of the pooled estimate was chosen after looking. It's a consistent hint that needs more players.

**How big is it?** Beyond their 40 times, players scouts call fast run about **0.3 mph faster** on deep plays than players they call slow (Figure 4). That's roughly half a yard over three seconds at full speed: enough to break a tie between similar prospects, not enough to re-rank a board.

Two disagreements, as illustrations rather than evidence:

- **Andrei Iosivas** ran a 4.43, faster than 70% of receivers in this cohort. His report: *"lacks the elite second gear."* On deep routes he runs 0.6 mph slower than a 4.43 predicts.
- **Terrion Arnold**'s tracked 40 ranked in the bottom fifth of defensive backs, but scouts liked his speed. On deep throws he plays 1.0 mph faster than his 40 predicts.

![Strip plot of game speed minus the 40-based prediction, by scout verdict (slow, mixed, fast), for WRs and DBs](../outputs/figures/writeup/fig4_scout_vs_stopwatch.png)
*Figure 4. Deep-play top speed minus what each player's 40 predicts, by the scouts' speed verdict. The spread within groups is wide; the averages differ by about 0.3 mph.*

## 6. What nobody can see

**Agility is a blind spot for the sensors.** Short-area differences between players are tiny: among receivers, the standard deviation of official 10-yard splits is about 0.03 seconds, a third of one 0.1-second tracking frame. Once we compared like with like, no tracked change-of-direction measure repeated reliably:

- **Route-drill cuts:** 1–4% of the variation belongs to the player.
- **Gauntlet braking:** reliable only because each receiver turns at a habitual angle; at equal angles it falls to about 0.2.
- **Backpedal-and-transition:** an apparent r = 0.77 came from a shorter 2024 recording of the drill; within a year (Figure 5) it disappears.

Scouts write about agility constantly, and our coders agree on it, but their agility grades didn't predict separation either (below). Only scouts claim to see agility, and nobody has yet shown what it predicts.

![Heatmap of repeat reliability for each drill and tracked measure; only the 40's top speed reaches 0.7](../outputs/figures/writeup/fig5_reliability.png)
*Figure 5. Correlation between a player's first and second attempt at a drill, same Combine year. Only the 40's top speed reaches 0.7. Cut-level checks are in the companion notebook.*

**Early-career separation is a blind spot for everyone.** Separation is the distance to the nearest defender when the ball is thrown. After accounting for route, depth and coverage, only about 1% of the play-to-play variation in separation belongs to the receiver. Over a season it adds up to a stable average (reliability 0.8), and that average is mostly the receiver's own. Comparing teammates, the team-season (coaching staff, quarterback, scheme) accounts for only about a sixth of it (17%, 3 to 35%). Yet no pre-draft measure we tested captures it:

- **Sensors:** no tracked measure predicted it.
- **Scouts' agility judgments:** partial r = 0.08 (−0.15 to 0.28).
- **The other six coded traits:** none cleared zero.

With samples this size, we can rule out strong pre-draft predictors of separation, not weak ones.

**Pass-rush get-off is a blind spot too.** In games it's measured almost perfectly (reliability 0.96), and rushers with quicker get-off times generate more pressure (r = 0.36, 0.16 to 0.55). About a third of a rusher's get-off level (32%, 19 to 49%) goes with his team-season, plausibly coaching and alignment. The Combine anticipates it only partly:

- **The official 10-yard split:** r = 0.23 as pre-registered, just short of our bar. It rises to 0.36 (0.11 to 0.59) with a finer adjustment for where each rusher lines up, our pre-registered robustness check.
- **Tracked burst** added nothing detectable beyond the split (partial r = 0.04).
- **Scouts' get-off grades** showed no relation (r = −0.04, −0.34 to 0.31, n = 41). Scouts praise nearly every rusher's first step: of 57 reports that discuss it, only 3 are critical, so the grade can't separate players.

## 7. A trust guide

| Trait | Trust the sensors? | Trust the scouts? | What to do |
|---|---|---|---|
| **Top speed** | ✅ Yes: near-perfect, carries into games | ✅ Yes: agrees with the sensors | Use the tracked 40 peak, not the gauntlet |
| **Game speed beyond the 40** | ❌ No: no detectable gain | ⚠️ Maybe: suggestive, ~0.3 mph | Use a scout's speed note as a tie-breaker between similar 40 times |
| **Agility / change of direction** | ❌ No: below 10 Hz resolution | ❓ Only source, unvalidated | Don't build a tracked agility score from 10 Hz drills |
| **Early-career separation** | ❌ No | ❌ No | Don't project it from the Combine; measure it in-season |
| **Pass-rush get-off** | ⚠️ Partly: 10-yd split modestly; tracked burst no gain | ❌ No: grades almost all positive | Measure it in-season against teammates in the same front: reliable and predictive of pressure |

*Table 1. The trust guide.*

**In practice**, this changes three things for a personnel department:

1. **Draft week:** report the tracked 40 peak, and drop drill speeds from the athletic profile.
2. **Draft week:** when two prospects' 40s are close, let the scout's speed note break the tie. A note that contradicts the 40 is a reason to re-watch deep reps, not a red flag on its own.
3. **In season:** switch to NFL tracking as soon as the snaps arrive. A rusher's get-off is reliable (0.8) after about 80 snaps, two or three games for a starter, and is best compared within the same front; a receiver's separation reaches 0.7 after about 200 routes, roughly six games. From then on, week-to-week numbers beat any pre-draft evaluation.

## 8. Limits

- **Small samples** (31–66 players per test): only moderate-to-large effects are detectable.
- **One scouting outlet**, several writers. Receiver results held with the main writer alone. Coverage of 2025 late-rounders is thin.
- **Early careers only:** at most three seasons. Positions are current roster positions. Receivers are observed only on plays where they ran a route. A defensive back's deep speed also depends on whom he covers, which we couldn't control.
- **Correlational throughout.** Draft position partly reflects scouts' views; we control for it where it matters. Every scouting and stopwatch result also holds with team-season context controlled (no r moves by more than 0.07).

## 9. The bottom line

Combine tracking measures one thing well: top speed. It hasn't replaced the scout. For speed beyond the stopwatch, scouts may still see a little the sensors can't, and for agility they're the only source, though an unvalidated one. For separation and pass-rush get-off, no pre-draft evaluation is reliable, and NFL tracking should take over within a few weeks of the season. Weight each source trait by trait, not wholesale.

---

## Appendix (not counted toward limits)

- **Companion notebook** (reproduces every number and figure from the competition files in a few minutes): [TODO at submission: link to the fresh public notebook].
- **Scouting-tag dataset** (codes only, no report text, keyed by `nfl_id`; publishing approved by the host in discussion 761886): <https://www.kaggle.com/datasets/titolee/bdb-2027-scouting-report-trait-codes>.
- **Repository and pre-registration log:** github.com/tleadon/NFLBigDataBowl2027 (public at submission).
  - `HYPOTHESES.md` records every amendment, agreement gate and result, pass or fail, with dates.
  - Key pre-registration commits: `10d9bde` (Oct 8, scouts vs. sensors), `76645c5` (Oct 14, DB replication), `50fffb4` (Nov 25, pass-rush scouting).
  - Notebooks `01`–`07` hold the full analyses.
- **Exploratory additions** (run after the confirmatory tests, logged Dec 3): Cohen's κ, the draft-slot robustness check, the 0.3 mph effect size, and the in-season snap counts (Spearman–Brown from per-snap reliability).
- **Team-season context** (Amendment 6, pre-registered Dec 3, results Dec 4): crossed random effects (player + team-season), using teammates and the few players who changed teams. The pre-registered team-season bootstrap gave unusable intervals and was replaced by a parametric bootstrap; the deviation was logged before the replacement ran.
- **Tests not shown in the body:**
  - DL burst from the tracked 40 vs. get-off (null).
  - WR gauntlet speed vs. separation (null).
  - Scout agility vs. separation, controlling for draft slot (null).
  - An exploratory inverse link between scouts' "bend" grades and pressure, treated as noise (post hoc, appears only with controls, n = 31).
- **Counts of scout–stopwatch disagreements, by rule:** these are threshold-sensitive, so they aren't used as evidence.
  - Loose (50th percentile): 16 cases. Games sided with the scouts in 9, the stopwatch in 4, and 3 were ties.
  - 60/40 rule: 12 cases, split 8 / 2 / 2.
  - Strict 70/30: 6 cases, split 2 / 2 / 2.
- **External data:** Pro Football Network pre-draft reports, accessed in line with its robots.txt. Only trait codes are kept, never report text.
- **Related public work:** "Combine Tracking Audit" (Dariush Afshar) and "What can a scout trust?" reach compatible conclusions on tracking reliability and 40 → game speed. Our contribution is the comparison with scouting evaluations. [TODO at submission: confirm links.]

<!--
v3 CHANGES (Dec 3), from a cold read scored against the rubric
- Workflow advice now matches the evidence: scout speed note = tie-breaker (appendix says disagreement counts aren't robust).
- Effect in football units: ~0.3 mph fast vs slow, about half a yard over 3 s at full speed. Pooling justified; draft-slot robustness added (exploratory, HYPOTHESES.md Dec 3).
- Nacua: dropped "best in linear modes"; Fig 1 caption explains the fastest-play choice.
- Gauntlet numbers disambiguated (0.09 to game, 0.01 to 40; 3rd of the 107 who ran it vs n = 62 in Fig 2).
- Agility: backpedal artifact tied to Fig 5's within-year design; "falls to about 0.2"; Table row no longer says "untested".
- Get-off: sign flipped so faster = more pressure; pre-registered 0.23 reported alongside the 0.36 robustness check.
- Cohen's κ and the 10-report sample size added; commit hashes moved to the appendix; dataset link added.
- "Rookie" → early-career where measures span up to three seasons.
- Table 1 (redundant with Fig 3) cut; captions on every figure; trust guide has text labels next to the symbols; week-to-week snap counts added.
- Figures: Fig 3 title "may carry"; Fig 4 retitled with the effect size, residual axis label, Iosivas label fixed; Fig 5 outlines cells ≥ 0.7.
- Second review (separate chat, Dec 3): §5 rebuilt on true pre-registration status (K2 all-routes 0.25 [−0.01, 0.50] failed; WR deep cut chosen after looking; route-mix control 0.19; V1 DB pre-registered replication). Fig 3 now shows all four estimates with status and the notebook's bootstrap CIs (it previously drew analytic Fisher CIs: WR deep −0.02..0.50 vs record 0.01..0.50; DB −0.09..0.55 vs −0.13..0.58). Get-off intervals added. "Adds nothing / don't relate at all" → "no detectable…". Separation defined; team/QB caveat. "Made the stopwatch better" dropped. 0.03 s = SD of 10-yd splits. Fig 5 alt text matches the figure.
- Body ≈ 1,850 words (tokens with letters or digits).
- Dec 4: team-season context (Amendment 6): separation mostly the receiver's (team share 0.17 [0.03, 0.35]); get-off about a third team (0.32 [0.19, 0.49]); all scouting/stopwatch r change ≤ 0.07 with team context.
OPEN
- [ ] Outside readers (football + non-football), Dec 10–16.
- [ ] Re-run the companion notebook on Kaggle with the dataset attached (push failed Dec 3: connection reset).
- [ ] Submission-day links: fresh public notebook, repo (public).
-->

<!-- DRAFT v1.1 · Nov 25, 2026 (figures wired in) · target ≤ 2,000 words in the body (appendix excluded) · [FIG n] = figure slot · [TODO] = open item -->

# What the Sensors Can't See
### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a future fifth-round receiver from BYU posted the fastest gauntlet speed of his class, according to Next Gen Stats, while catching seven passes across the field. In our data he ranks 3rd of 106 receivers. As a rookie he set the NFL record for receiving yards by a rookie. A sensor success story, it seems.

Except it isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of rookie receivers. His separation at the throw ranks in the **10th**. The trait the sensors loved isn't what made him great. His pre-draft scouting report saw it coming: *"best in linear modes,"* *"near-elite body control in contested situations."* He won by catching the ball in traffic, not by running away from anyone.

![Puka Nacua: fastest Combine gauntlet rep (left) beside his 70-yard touchdown vs. Cleveland, 2023 week 13 (right), with live speed traces](../outputs/animations/puka_nacua.gif)
*Figure 1. Tracking data only, at 10 Hz. Our tracking reproduces the 21.3 mph Next Gen Stats published for this play.* [TODO: re-export at writeup size; commit the final GIF]

Every prospect now runs the Combine wearing 10 Hz sensors, and the numbers are seductive. This entry asks a practical question for scouting departments: **for which traits should you trust the tracked number, for which should you trust your scouts, and for which should you trust neither?**

## 2. Why this matters now

The traditional agility tests are disappearing. **Over half of the prospects in this dataset have no official 3-cone or short-shuttle time**, while every one of them has tracked position drills. If tracking is going to replace the stopwatch, teams need to know what it actually measures. Scouts' written evaluations are the other information source every team already has, and nobody has tested them against the sensors.

## 3. How we tested it

We combined three sources for the 2023–2025 rookie classes:

- **Sensors:** the competition's Combine tracking (40-yard dash, gauntlet, position drills).
- **Games:** the competition's regular-season tracking and per-play results.
- **Scouts:** pre-draft reports from Pro Football Network for 218 receivers, defensive backs and pass rushers.

Each movement statement in a report was coded with a fixed codebook (*top speed*, *burst*, *agility*, *route sharpness*…) as positive, negative or mixed. For example, *"lacks the elite second gear"* is top speed, negative. A second coder independently re-tagged random reports. Agreement on the key traits had to reach 70% before any test could run. Receivers passed at 78–88%, and pass rushers at 100%. Defensive backs failed the first time (44%), so we tightened the speed rules, re-tagged, and passed on a fresh sample (75%).

Three rules kept us honest:

1. **Reliability first.** Before linking anything to games, we checked whether each tracked measure repeats when the same player runs the same drill twice, within the same Combine year.
2. **Pre-registration.** Every hypothesis, metric definition and pass/fail threshold was committed to our repository before the test ran (e.g. commits `ce70354`, Oct 8, and `34c89e6`, Oct 14). Failed tests are reported alongside passed ones.
3. **Fresh-sample replication.** A pattern found in receivers was re-tested on defensive backs, a group we hadn't yet examined.

## 4. Where the sensors shine: top speed

Tracked top speed in the 40 is essentially perfect. A player's two runs agree at r = 0.99, and the tracked peak matches the official 40 time at r = −0.98. Better still, it **carries into games**: among rookie receivers, tracked 40 top speed predicts in-game top speed at r = 0.57 (95% CI 0.42 to 0.70).

Scouts see speed too. Their speed language agrees with the sensors at r = 0.52 (95% CI 0.35 to 0.67).

But "football speed" from the sensors doesn't hold up. Gauntlet top speed, speed while catching, repeats moderately for each player, yet it's unrelated to 40 speed (r = 0.01), to size, and to jumps. It adds nothing to the 40 for predicting game speed (partial r = 0.15, CI −0.13 to 0.42). Reports from the Combine suggest why: many receivers deliberately slow down in the gauntlet to secure catches. Nacua's 98th-percentile gauntlet speed was a catching style, not an athletic trait.

![Two scatter plots: tracked 40 top speed vs in-game top speed (r = 0.57); gauntlet top speed vs in-game top speed (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)

## 5. Where scouts add something: speed the stopwatch misses

Two receivers can run the same 40 and play at different speeds. Do scouts notice which one plays faster?

**A little, and consistently.** Holding the tracked 40 fixed, scouts' speed judgments still predict how fast a player runs on deep plays, where every receiver or defender has the chance to reach top speed:

| Group | Players | Scout speed → game speed, beyond the 40 |
|---|---|---|
| Wide receivers (deep routes) | 51 | r = 0.26 (−0.02 to 0.50) |
| Defensive backs (deep throws; pre-registered replication) | 35 | r = 0.26 (−0.09 to 0.55) |
| **Combined** | **86** | **r = 0.26 (0.04 to 0.45)** |

![Forest plot: scout speed notes vs game speed beyond the 40, r = 0.26 for WRs, DBs and both combined](../outputs/figures/writeup/fig3_scout_speed_forest.png)

Neither group clears the bar alone; samples of 35–50 players are small. The two independent groups give the same estimate, and together they exclude zero. That is a modest but real signal, and we report it as **suggestive rather than proven**: the pre-registered single-group tests didn't pass on their own, and the combined estimate was a planned exploratory analysis.

What does that look like on a draft board? Two examples where scouts and the stopwatch disagreed:

- **Andrei Iosivas** ran a 4.43, faster than 70% of the receivers in this cohort. His report: *"lacks the elite second gear."* On deep routes he runs 0.6 mph slower than a 4.43 predicts.
- **Terrion Arnold**'s tracked 40 ranked in the bottom fifth of defensive backs, but scouts liked his speed. On deep throws he plays 1.0 mph faster than his 40 predicts.

These are illustrations, not extra evidence. Counting every such disagreement, the games side with the scouts more often than with the stopwatch, but how often depends on how strictly "disagree" is defined (appendix).

![Strip plot of game speed vs the 40-based prediction, by scout verdict (slow, mixed, fast), for WRs and DBs](../outputs/figures/writeup/fig4_scout_vs_stopwatch.png)

## 6. What nobody can see

**Agility is a blind spot for the sensors.** Within a position, official 10-yard splits differ by only about 0.03 seconds (receivers). That's a third of one 0.1-second tracking frame, and each recording begins with the player already moving. No tracked measure of change of direction repeated reliably once we compared like with like:

- **Route-drill cuts:** only 1–4% of the variation belongs to the player.
- **Gauntlet braking:** reliable only because each player turns at a habitual angle. At equal angles it vanishes.
- **Backpedal-and-transition:** an apparent r = 0.77 was an artifact, because the drill was recorded in a shorter form in 2024.

Scouts write about agility constantly, and their two coders agree on it. So agility is something only scouts claim to see.

![Heatmap of repeat reliability for each drill and tracked measure; only top speed is consistently reliable](../outputs/figures/writeup/fig5_reliability.png)

**Rookie separation is a blind spot for everyone.** After accounting for route, depth and coverage, only about 1% of the play-to-play variation in separation belongs to the receiver. Over a season, though, that adds up: a receiver's average separation is quite stable (reliability 0.8). There is a real player trait here. No pre-draft measure captures it. Neither tracked measures nor any scouting trait predicted it: scouts' agility judgments came in at partial r = 0.08 (CI −0.15 to 0.30), and none of seven tagged traits cleared zero. For rookies, getting open appears to be mostly about role, scheme and quarterback, not a pre-draft trait.

**Pass-rush get-off is a blind spot too.** In games it's measured almost perfectly (reliability 0.96), and it matters: faster get-off goes with more pressure (r = −0.36). But the Combine barely anticipates it. The official 10-yard split relates only modestly (r = 0.36), tracked burst adds nothing beyond it, and scouts' get-off grades don't relate at all (r = −0.04, CI −0.34 to 0.31, n = 41). The reason is telling: scouts praise nearly every rusher's first step. Of 57 reports that discuss it, only 3 are critical, so the grade can't separate players.

## 7. A trust guide

| Trait | Trust the sensors | Trust the scouts | Notes |
|---|---|---|---|
| **Top speed** | ✅ Near-perfect, carries into games | ✅ Agrees with the sensors | Use the tracked 40 peak, not the gauntlet |
| **Game speed beyond the 40** | ❌ Drill speed adds nothing | ⚠️ Modest signal | Don't discard a scout's speed note just because the 40 disagrees |
| **Agility / change of direction** | ❌ Below 10 Hz resolution | ❓ The only source, untested against outcomes | Don't build a tracked agility score from 10 Hz drills |
| **Rookie separation** | ❌ | ❌ | Neither predicts it; judge it on NFL tape |
| **Pass-rush get-off** (linemen) | ⚠️ Official 10-yd split modestly; tracked burst adds nothing | ❌ Grades almost all positive; no signal | Judge it on NFL tape: in-game get-off is reliable and predicts pressure |

[TABLE 1: the trust guide above.]

## 8. Limits

- **Small samples.** 35–66 players per test, so only moderate-to-large effects are detectable. Every result is reported with its interval.
- **One scouting outlet**, several writers. Receiver results held when restricted to the main writer. Coverage of 2025 late-rounders is thin.
- **Rookie contracts only:** at most three seasons, and receivers are observed only on plays where they ran a route.
- **Positions** come from the current NFL roster position, not the draft position.
- **Correlational throughout.** Draft position partly reflects scouts' views; we control for it where it matters.

## 9. The bottom line

Combine tracking has made the stopwatch better at one thing: top speed. It hasn't replaced the scout. For speed beyond the stopwatch and for agility, the human evaluation still carries information the sensors can't. For rookie separation, nobody's pre-draft evaluation does. Teams should weight each source trait by trait, not wholesale.

---

## Appendix (not counted toward limits)

- **Notebooks:** `01_data_audit` → `06_db_scout_speed` [TODO: link the public Kaggle notebook].
- **Pre-registration log** with every amendment, gate and result, pass or fail: `HYPOTHESES.md` [TODO: link; decide whether to make the repo public].
- **Codebooks, agreement tables, and disagreement cases.** Scouts vs. stopwatch disagreements by rule: loose (50th pct) 16 cases, games sided with scouts 9 / stopwatch 4 / ties 3; 60/40 rule 12 cases, 8 / 2 / 2; strict 70/30 6 cases, 2 / 2 / 2.
- **External data:** Pro Football Network pre-draft reports (robots.txt allows the agent used). Only trait codes are retained, never report text. [TODO: decide whether to publish tags as a Kaggle dataset, given host thread 760842.]
- **Supporting public work we build on:** "Combine Tracking Audit" (Dariush Afshar) and "What can a scout trust?" (reliability atlas). [TODO: confirm links and wording.]

<!--
OPEN ITEMS FOR v2
- [ ] Word count: body is currently ~1,700–1,900 words; recount after edits.
- [ ] FIG 2 exists (outputs/figures/03_speed_translation.png); FIG 5 exists (02_drill_reliability.png, polish labels); FIG 1 animation exists (re-export at writeup size).
- [x] Figures 2–5 built by `src/figures.py` (shared definitions in `src/measures.py`, verified to reproduce every published number).
- [x] Disagreement count checked: NOT robust (2/2/2 at 70/30), so moved to the appendix; the body keeps the two examples only.
- [x] DL reports tagged (Amendment 5, notebook 07): null; trust-guide row and section 6 updated.
- [ ] Verify Nacua's rookie receiving-yards record (1,486 in 2023) and the NGS gauntlet claim (20.06 mph, fastest WR 2023) against a source; cite both.
- [ ] Re-check every number against notebooks before v2.
-->

<!-- DRAFT v2 · Nov 25, 2026 · body ≤ 2,000 words (appendix excluded) · numbers of record = companion notebook output (kaggle/build_notebook.py) · image paths are repo-relative; upload to the Kaggle Writeup at submission -->

# What the Sensors Can't See
### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a receiver from BYU ran the fastest gauntlet of his class, according to Next Gen Stats: top speed while catching passes across the field. He was drafted in the fifth round and broke the NFL rookie records for catches (105) and receiving yards (1,486). A sensor success story, it seems.

It isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of rookie receivers in this data, and his separation at the throw ranks in the **9th**. The trait the sensors loved isn't what made him great. His pre-draft scouting report saw that coming: *"best in linear modes,"* *"near-elite body control in contested situations."* He wins by catching the ball in traffic, not by running away from people.

![Puka Nacua: fastest Combine gauntlet rep (left) beside his 70-yard touchdown vs. Cleveland, 2023 week 13 (right), with live speed traces](../outputs/figures/writeup/fig1_nacua.gif)
*Figure 1. Nacua's fastest gauntlet rep beside his fastest NFL play. Tracking data only, at 10 Hz. Our tracking reproduces the 21.3 mph Next Gen Stats published for this touchdown.*

Every prospect now runs the Combine wearing 10 Hz sensors, and the numbers are seductive. This entry asks a practical question for scouting departments: **for which traits should you trust the tracked number, for which should you trust your scouts, and for which should you trust neither?**

## 2. Why this matters now

The agility tests are disappearing: **over half of the prospects in this data have no official 3-cone or short-shuttle time**, while every one of them has tracked position drills. If tracking is going to replace the stopwatch, teams need to know what it actually measures. And the other source every team already has, its scouts' written evaluations, has never been tested against the sensors.

## 3. How we tested it

We combined three sources for the 2023–2025 rookie classes:

- **Sensors:** the competition's Combine tracking (40-yard dash, gauntlet, position drills).
- **Games:** the competition's regular-season tracking and per-play results. These are the core of every test.
- **Scouts:** pre-draft reports from Pro Football Network for 218 receivers, defensive backs and pass rushers.

Every movement statement in a report was coded with a fixed codebook (*top speed*, *burst*, *agility*, *get-off*…) as positive, negative or mixed, without looking at any player data. *"Lacks the elite second gear"* is top speed, negative. A second coder independently re-coded random reports, and agreement on the traits being tested had to reach 70% before any test ran:

- Receivers passed at 78–88%.
- Pass rushers passed at 100%.
- Defensive backs failed at first (44%), so we tightened the speed rules, re-coded, and passed on a fresh sample (75%).

Three rules kept us honest:

1. **Reliability first.** Before linking anything to games, we checked whether each tracked measure repeats when the same player runs the same drill twice in the same Combine year.
2. **Pre-registration.** Every hypothesis, measure and pass/fail threshold was committed to our public repository before its test ran (e.g. `ce70354`, Oct 8; `34c89e6`, Oct 14; `2900563`, Nov 25). Failed tests are reported alongside passed ones.
3. **Fresh-sample replication.** A pattern found in receivers was re-tested on defensive backs, a group we hadn't examined.

## 4. Where the sensors shine: top speed

Tracked top speed in the 40 is essentially perfect. A player's two runs agree at r = 0.99, and the tracked peak matches the official 40 time at r = −0.98. It also **carries into games**: among rookie receivers, tracked 40 top speed predicts in-game top speed at r = 0.57 (95% CI 0.42 to 0.70).

Scouts see speed too. Their speed language agrees with the sensors at r = 0.52 (0.35 to 0.67).

"Football speed" from the sensors doesn't hold up, though. Gauntlet top speed repeats moderately for each receiver, yet it's unrelated to 40 speed (r = 0.01), to size and to jumps. It adds nothing to the 40 for predicting game speed (partial r = 0.15, −0.12 to 0.42). Observers at the Combine note why: many receivers deliberately slow down in the gauntlet to secure catches. Nacua's gauntlet speed (3rd of 107 receivers) was a catching style, not an athletic trait.

![Two scatter plots: tracked 40 top speed vs in-game top speed (r = 0.57); gauntlet top speed vs in-game top speed (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)

## 5. Where scouts add something: speed the stopwatch misses

Two receivers can run the same 40 and play at different speeds. Do scouts notice which one plays faster?

**A little, and consistently.** Holding the tracked 40 fixed, scouts' speed judgments still predict how fast a player runs on deep plays, where everyone has the chance to reach top speed:

| Group | Players | Scout speed → game speed, beyond the 40 |
|---|---|---|
| Wide receivers (deep routes) | 51 | r = 0.26 (−0.02 to 0.50) |
| Defensive backs (deep throws; pre-registered replication) | 35 | r = 0.26 (−0.09 to 0.55) |
| **Combined** | **86** | **r = 0.26 (0.04 to 0.45)** |

*Table 1. Partial correlation between scouts' speed judgments and in-game top speed on deep plays, holding tracked 40 speed fixed (95% CIs).*

![Forest plot: scout speed notes vs game speed beyond the 40, r = 0.26 for WRs, DBs and both combined](../outputs/figures/writeup/fig3_scout_speed_forest.png)

Neither group clears the bar alone; 35–51 players is a small sample. But two independent groups give the same estimate, and together they exclude zero. We call it **suggestive rather than proven**: the single-group tests were the pre-registered ones and didn't pass on their own, and the combined estimate was a planned exploratory analysis.

Two players where scouts and the stopwatch disagreed show what this means on a draft board:

- **Andrei Iosivas** ran a 4.43, faster than 70% of receivers in this cohort. His report: *"lacks the elite second gear."* On deep routes he runs 0.6 mph slower than a 4.43 predicts.
- **Terrion Arnold**'s tracked 40 ranked in the bottom fifth of defensive backs, but scouts liked his speed. On deep throws he plays 1.0 mph faster than his 40 predicts.

These are illustrations, not extra evidence.

![Strip plot of game speed vs the 40-based prediction, by scout verdict (slow, mixed, fast), for WRs and DBs](../outputs/figures/writeup/fig4_scout_vs_stopwatch.png)

## 6. What nobody can see

**Agility is a blind spot for the sensors.** Within a position, official 10-yard splits differ by only about 0.03 seconds (receivers). That's a third of one 0.1-second tracking frame, and every recording starts with the player already moving. Once we compared like with like, no tracked measure of change of direction repeated reliably:

- **Route-drill cuts:** 1–4% of the variation belongs to the player.
- **Gauntlet braking:** reliable only because each receiver turns at a habitual angle; at equal angles it vanishes.
- **Backpedal-and-transition:** an apparent r = 0.77 was an artifact; the drill was recorded in a shorter form in 2024.

Scouts write about agility constantly, and our two coders agree on it, so agility is something only scouts claim to see.

![Heatmap of repeat reliability for each drill and tracked measure; only top speed is consistently reliable](../outputs/figures/writeup/fig5_reliability.png)

**Rookie separation is a blind spot for everyone.** After accounting for route, depth and coverage, only about 1% of the play-to-play variation in separation belongs to the receiver. Over a season that adds up: a receiver's average is quite stable (reliability 0.8). So there's a real player trait, but no pre-draft measure captures it:

- **Sensors:** no tracked measure predicted it.
- **Scouts' agility judgments:** partial r = 0.08 (−0.15 to 0.28).
- **The other six coded traits:** none cleared zero.

For rookies, getting open looks like a product of role, scheme and quarterback more than anything visible before the draft.

**Pass-rush get-off is a blind spot too.** In games it's measured almost perfectly (reliability 0.96), and it matters: faster get-off goes with more pressure (r = −0.36). The Combine barely anticipates it:

- **The official 10-yard split** relates only modestly (r = 0.36, after adjusting for where each rusher lines up).
- **Tracked burst** adds nothing beyond the split.
- **Scouts' get-off grades** don't relate at all (r = −0.04, −0.34 to 0.31, n = 41). Scouts praise nearly every rusher's first step: of 57 reports that discuss it, only 3 are critical, so the grade can't separate players.

## 7. A trust guide

| Trait | Trust the sensors? | Trust the scouts? | What to do |
|---|---|---|---|
| **Top speed** | ✅ Near-perfect, carries into games | ✅ Agrees with the sensors | Use the tracked 40 peak, not the gauntlet |
| **Game speed beyond the 40** | ❌ Drill speed adds nothing | ⚠️ Modest signal | When a scout's speed note contradicts the 40, send the prospect back for film review on deep reps |
| **Agility / change of direction** | ❌ Below 10 Hz resolution | ❓ The only source; untested against outcomes | Don't build a tracked agility score from 10 Hz drills |
| **Rookie separation** | ❌ | ❌ | Don't project it from the Combine; evaluate it on NFL tape |
| **Pass-rush get-off** | ⚠️ 10-yd split modestly; tracked burst adds nothing | ❌ Grades almost all positive | Grade it from in-game tracking: reliable and predictive of pressure |

*Table 2. The trust guide.*

**In practice**, this changes three things in a draft-week workflow:

1. Report the tracked 40 peak, and drop drill speeds from the athletic profile.
2. Flag every prospect whose scout speed note and stopwatch disagree for a second look.
3. For receivers' separation and rushers' get-off, wait for NFL snaps. In-season tracking measures both reliably within a season.

## 8. Limits

- **Small samples:** 31–66 players per test, so only moderate-to-large effects are detectable. Every result is reported with its interval.
- **One scouting outlet**, several writers. Receiver results held with the main writer alone. Coverage of 2025 late-rounders is thin.
- **Rookie contracts only:** at most three seasons. Receivers are observed only on plays where they ran a route.
- **Positions** are current NFL roster positions, not draft positions.
- **Correlational throughout.** Draft position partly reflects scouts' views; we control for it where it matters.

## 9. The bottom line

Combine tracking has made the stopwatch better at one thing: top speed. It hasn't replaced the scout. For speed beyond the stopwatch, the human evaluation still carries a little information the sensors can't; for agility, it's the only evaluation there is. For rookie separation and pass-rush get-off, nobody's pre-draft evaluation is reliable, and NFL tracking should take over as soon as the snaps arrive. Teams should weight each source trait by trait, not wholesale.

---

## Appendix (not counted toward limits)

- **Companion notebook** (reproduces every number and figure from the competition files in ~3 minutes): [TODO at submission: link to the fresh public notebook].
- **Repository and pre-registration log:** github.com/tleadon/NFLBigDataBowl2027 (public at submission). `HYPOTHESES.md` records every amendment, agreement gate and result, pass or fail, with dates; notebooks `01`–`07` hold the full analyses.
- **Tests not shown in the body:**
  - DL burst from the tracked 40 vs. get-off (null).
  - WR gauntlet speed vs. separation (null).
  - Scout agility vs. separation, controlling for draft slot (null).
  - An exploratory inverse link between scouts' "bend" grades and pressure, treated as noise (post hoc, appears only with controls, n = 31).
- **Scouts vs. stopwatch disagreement counts by rule:** loose (50th percentile) 16 cases, games sided with scouts 9 / stopwatch 4 / ties 3; 60/40 rule 12 cases, 8 / 2 / 2; strict 70/30 6 cases, 2 / 2 / 2. Not robust, so not used as evidence.
- **External data:** Pro Football Network pre-draft reports, accessed in line with its robots.txt. Only trait codes are kept, never report text. [TODO: dataset link, pending host reply in thread 761886.]
- **Related public work:** "Combine Tracking Audit" (Dariush Afshar) and "What can a scout trust?" reach compatible conclusions on tracking reliability and 40 → game speed. Our contribution is the comparison with scouting evaluations. [TODO at submission: confirm links.]

<!--
v2 CHANGES (Nov 25)
- Numbers of record from the companion notebook: S1 CI −0.12..0.42; K3 CI −0.15..0.28; separation share 1.1%/route (ANOVA), player-mean reliability 0.8.
- Nacua facts verified: rookie records 105 rec / 1,486 yds (NFL.com, Guinness); game-speed 12th pct and separation 9th pct among 68 WRs (writeup definitions); gauntlet 3rd of 107.
- Fig 1 re-exported at 880 px (outputs/figures/writeup/fig1_nacua.gif, 0.6 MB).
- Added "In practice" workflow paragraph; trust guide now has actionable "What to do" column.
OPEN
- [ ] Outside readers (football + non-football), Dec 10–16.
- [ ] Final word count after reader edits; currently see counter in commit message.
- [ ] Submission-day links: fresh public notebook, repo (public), dataset (if approved).
-->

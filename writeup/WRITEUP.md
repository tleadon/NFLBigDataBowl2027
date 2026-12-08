<!-- DRAFT v4 · Dec 8, 2026 · everything from the title to the bottom line ≤ 2,000 words, counting captions, alt text and the table · numbers of record = companion notebook output (kaggle/build_notebook.py) · image paths are repo-relative; upload to the Kaggle Writeup at submission -->

# What the Sensors Can't See
### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a receiver from BYU ran one of the fastest gauntlets of his class, according to Next Gen Stats: top speed while catching passes across the field. He was drafted in the fifth round and broke the NFL rookie records for catches (105) and receiving yards (1,486). A sensor success story, it seems.

It isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of receivers in this data, and his separation at the throw ranks in the **9th**. The trait the sensors loved isn't what made him great. His pre-draft scouting report described a different player: *"near-elite body control in contested situations."* He wins by catching the ball in traffic, not by running away from people.

![Nacua's Combine gauntlet rep beside his 70-yard touchdown in 2023, with live speed traces](../outputs/figures/writeup/fig1_nacua.gif)
*Figure 1. Nacua's gauntlet rep (left) and his fastest NFL play, 21.3 mph (right); his typical game speed is 12th percentile.*

Every prospect now runs the Combine wearing 10 Hz sensors, and the numbers are seductive. Our question: **for which traits should you trust the tracked number, for which should you trust your scouts, and for which should you trust neither?**

## 2. Why this matters now

The agility tests are disappearing: **over half of the prospects in this data have no official 3-cone or short-shuttle time**, but every one has tracked position drills. If tracking is to replace the stopwatch, teams need to know what it measures. Written scouting evaluations have, as far as we can find, never been tested against it.

## 3. How we tested it

We combined the competition's Combine tracking (40-yard dash, gauntlet, position drills) and its regular-season tracking and per-play results with public pre-draft reports by Pro Football Network's draft analysts for 218 receivers, defensive backs and pass rushers. We call them "scouts" for short; they are not team scouts. 2023–2025 draft classes, first one to three NFL seasons.

Every movement statement was coded with a fixed codebook (*top speed*, *burst*, *agility*, *get-off*…) as positive, negative or mixed, without looking at any player data: *"lacks the elite second gear"* is top speed, negative. A second coder re-coded 10 random reports per position group, and agreement on the tested traits had to reach 70% before any test ran:

- Receivers: 78–88% (Cohen's κ 0.61–0.71).
- Pass rushers: 100%, though nearly every code was positive.
- Defensive backs failed at first (44%); we tightened the speed rules and passed on a fresh sample (75%, κ 0.57).

Two rules kept us honest. **Reliability first:** a tracked measure must repeat when a player runs the same drill twice in a year before we link it to games. **Pre-registration:** every hypothesis, measure and threshold was committed to our public repository before its test ran (appendix); failures are reported, and anything chosen afterwards is labelled exploratory.

## 4. Where the sensors shine: top speed

Tracked top speed in the 40 is essentially perfect. A player's two runs agree at r = 0.99, and the tracked peak matches the official 40 time at r = −0.98. It also **carries into games**: among receivers, tracked 40 top speed predicts in-game top speed at r = 0.57 (95% CI 0.42 to 0.70).

Scouts see speed too, or read the 40: their speed language agrees with the sensors at r = 0.52 (0.35 to 0.67).

"Football speed" from the sensors doesn't hold up, though. Gauntlet top speed repeats moderately (0.54) but barely relates to in-game top speed (r = 0.09, Figure 2) or to 40 speed (r = 0.01), and adds no detectable value beyond the 40 (partial r = 0.15, −0.12 to 0.42). Nacua's gauntlet (3rd of the 107 receivers who ran it) said little about his game speed.

![Scatter plots: 40 top speed vs in-game top speed (r = 0.57); gauntlet vs in-game (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)
*Figure 2. Receivers with both drills and enough NFL routes (n = 62).*

**Speed isn't production, though.** We pre-registered whether game speed turns into yards per route run, measuring speed on untargeted routes so a long catch-and-run can't inflate both. It didn't: r = −0.27 (−0.49 to 0.00, n = 62), and the 40 itself gave 0.02. Faster rookies run more go routes and are targeted less per route; holding route mix fixed, the link is 0.09 (−0.15 to 0.33). For rookies, speed decides the role, not the output (Figure 3): Nacua's story, in aggregate.

![Scatter: faster receivers run more vertical routes and gain fewer yards per route](../outputs/figures/writeup/fig_speed_production.png)
*Figure 3. Split at the median share of vertical routes.*

## 5. Where scouts may add something: speed the stopwatch misses

Two receivers with the same 40 can play at different speeds. Do scouts notice?

**Possibly, a little.** Holding the tracked 40 fixed, our pre-registered receiver test found scouts' speed judgments predicting in-game top speed at partial r = 0.25, just short of excluding zero (−0.01 to 0.50). Part of that is role: receivers scouts call fast run more vertical routes, and controlling for route mix lowers it to 0.19. On deep routes, where everyone can reach top speed, it was 0.26 (0.01 to 0.50), but we chose that cut after seeing the data.

So we pre-registered a replication on new players: defensive backs covering throws of 15+ yards. Same estimate, 0.26, with a wide interval (−0.13 to 0.58, n = 35). Pooled with the receivers' deep-route estimate: r = 0.26 (0.04 to 0.45), and 0.29 with draft slot also held fixed.

![Forest plot: four estimates near r = 0.25; the pre-registered intervals include zero, the exploratory ones exclude it](../outputs/figures/writeup/fig3_scout_speed_forest.png)
*Figure 4. Scouts' speed judgments vs. game top speed beyond the 40, by pre-registration status (95% CIs).*

We call it **suggestive, not proven** (Figure 4): neither pre-registered test passed, and the pooled estimate rests on a receiver cut chosen after looking, so it is exploratory too. It's a consistent hint that needs more players.

**How big is it?** Beyond their 40 times, players scouts call fast run about **0.3 mph faster** on deep plays than players they call slow (Figure 5). That's roughly half a yard over three seconds at full speed: enough to break a tie between similar prospects, not enough to re-rank a board.

Two illustrations, not evidence:

- **Andrei Iosivas** ran a 4.43 (faster than 70% of receivers here); his report: *"lacks the elite second gear."* On deep routes he runs 0.6 mph slower than a 4.43 predicts.
- **Terrion Arnold**'s tracked 40 ranked in the bottom fifth of defensive backs, but scouts liked his speed. On deep throws he plays 1.0 mph faster than his 40 predicts.

![Strip plot of game speed minus the 40's prediction, by scout verdict, for WRs and DBs](../outputs/figures/writeup/fig4_scout_vs_stopwatch.png)
*Figure 5. Deep-play top speed minus what each player's 40 predicts, by scouts' verdict.*

## 6. What nobody can see

**Agility is a blind spot for the sensors.** Short-area differences are tiny: among receivers, official 10-yard splits vary by about 0.03 seconds (one standard deviation), a third of one 0.1-second tracking frame. Once we compared like with like (same drill, same year, same turn angle), no tracked change-of-direction measure from route drills, the gauntlet or backpedal drills repeated reliably (Figure 6).

Scouts write about agility constantly, but their agility grades didn't predict separation either (below): they're the only source, and an unvalidated one.

![Heatmap of repeat reliability by drill and measure; only the 40's top speed reaches 0.7](../outputs/figures/writeup/fig5_reliability.png)
*Figure 6. Correlation between a player's two attempts at a drill in the same Combine year.*

**Early-career separation is a blind spot for everyone.** Separation is the distance to the nearest defender when the ball is thrown. After accounting for route, depth and coverage, only about 1% of play-to-play separation belongs to the receiver, but over a season it adds up to a stable average (reliability 0.8) that is mostly his own: comparing teammates, the team-season (coaches, quarterback, scheme) accounts for about a sixth (17%, 3 to 35%). No pre-draft measure we tested captures it:

- **Sensors:** no tracked measure predicted it.
- **Scouts' agility judgments:** partial r = 0.08 (−0.15 to 0.28).
- **The other six coded traits:** none cleared zero.

With samples this size, we can rule out strong pre-draft predictors, not weak ones. Nor did separation pay off for rookies: on untargeted routes it was unrelated to yards per route (r = −0.10, −0.33 to 0.17, pre-registered).

**Pass-rush get-off is mostly hidden before the draft.** In games, a season's get-off average is measured almost perfectly (reliability 0.96), and quicker rushers generate more pressure (r = 0.36, 0.16 to 0.55): the clearest production link in this study. About a third of a rusher's level (32%, 19 to 49%) goes with his team-season, plausibly coaching and alignment. The Combine anticipates it only partly:

- **The official 10-yard split:** r = 0.23 as pre-registered (−0.01 to 0.45), narrowly failing; 0.36 (0.11 to 0.59) in our pre-registered robustness check, which adjusts for where each rusher lines up.
- **Tracked burst** added nothing detectable beyond the split (partial r = 0.04).
- **Scouts' get-off grades** showed no relation (r = −0.04, −0.34 to 0.31, n = 41). Scouts praise nearly every rusher's first step (only 3 of 57 reports are critical), so the grade can't separate players.

## 7. A trust guide

| Trait | Trust the sensors? | Trust the scouts? | What to do |
|---|---|---|---|
| **Top speed** | ✅ Yes: near-perfect, carries into games | ✅ Yes: agrees with the sensors | Use the tracked 40 peak, not the gauntlet; expect role, not yards |
| **Game speed beyond the 40** | ❌ No: no detectable gain | ⚠️ Maybe: suggestive, ~0.3 mph | Use a scout's speed note to break ties between similar 40s |
| **Agility / change of direction** | ❌ No: doesn't repeat reliably | ❓ Only source, unvalidated | Don't build tracked agility scores from 10 Hz drills |
| **Early-career separation** | ❌ No | ❌ No | Don't project it from the Combine; measure it in-season |
| **Pass-rush get-off** | ⚠️ Partly: 10-yd split, modestly | ❌ No: grades almost all positive | Measure in-season, within the same front: reliable, predicts pressure |

*Table 1. The trust guide.*

**In practice**, for a personnel department:

1. **Draft week:** report the tracked 40 peak as a speed and role indicator, and drop drill speeds from the athletic profile.
2. **Draft week:** when two prospects' 40s are close, let the scout's speed note break the tie. A note contradicting the 40 is a reason to re-watch deep reps, not a red flag.
3. **In season:** switch to NFL tracking as soon as the snaps arrive. A rusher's get-off average reaches reliability 0.8 after about 80 snaps, two or three games, best compared within the same front; a receiver's separation reaches 0.7 after about 200 routes, roughly six games.

## 8. Limits

- **Small samples** (31–66 players per test): only moderate-to-large effects are detectable.
- **One public outlet, not team scouts.** Receiver results held with the main writer alone; 2025 late-rounders are thinly covered.
- **Early careers only** (at most three seasons); a defensive back's deep speed also depends on whom he covers.
- **Correlational throughout.** Draft slot partly reflects scouts' views; we control for it where it matters. With team-season context controlled, every scouting and stopwatch estimate kept its sign and moved by 0.07 or less.

## 9. The bottom line

Combine tracking measures one thing well: top speed, and even that forecasts a rookie's role more than his yards. It hasn't replaced the scout. Scouts may still see a little speed the stopwatch misses, and are the only, unvalidated, source on agility. For separation and get-off, no pre-draft evaluation is reliable, and NFL tracking should take over within weeks. Weight each source trait by trait, not wholesale.

---

## Appendix (not counted toward limits)

- **Companion notebook** (reproduces every number and figure from the competition files in a few minutes): [TODO at submission: link to the fresh public notebook].
- **Scouting-tag dataset** (codes only, no report text, keyed by `nfl_id`; publishing approved by the host in discussion 761886): <https://www.kaggle.com/datasets/titolee/bdb-2027-scouting-report-trait-codes>.
- **Repository and pre-registration log:** github.com/tleadon/NFLBigDataBowl2027 (public at submission).
  - `HYPOTHESES.md` records every amendment, agreement gate and result, pass or fail, with dates.
  - Key pre-registration commits: `10d9bde` (Oct 8, scouts vs. sensors), `76645c5` (Oct 14, DB replication), `50fffb4` (Nov 25, pass-rush scouting), `3f174c6` (Dec 8, production).
  - Notebooks `01`–`07` hold the full analyses.
- **Exploratory additions** (run after the confirmatory tests, logged Dec 3): Cohen's κ, the draft-slot robustness check, the 0.3 mph effect size, and the in-season snap counts (Spearman–Brown from per-snap reliability).
- **Production** (Amendment 7, pre-registered Dec 8, commit `3f174c6`): yards per route run for 62 WRs (≥ 100 routes; split-half reliability 0.84). Untargeted-route top speed r = −0.27 [−0.49, 0.00], separation −0.10 [−0.33, 0.17], tracked 40 0.02 [−0.22, 0.25]: all fail. Exploratory diagnostics: speed relates to fewer targets per route (−0.32), not fewer yards per target (−0.07); with vertical-route share held fixed, 0.09 [−0.15, 0.33]. A pre-throw speed measure using every route agrees with the untargeted one at r = 0.98, so selecting untargeted routes isn't the cause.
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
- Dec 8 v4, from a judge-style cold read (~7.0/10) and Amendment 7: production link added (speed → role, not yards; separation no payoff); 'scouts' defined as PFN draft analysts; pooled estimate labelled exploratory in text (matches Fig 3); Nacua 'one of the fastest' (3rd of 107); gauntlet 'slow down' speculation cut; get-off heading softened; D0 CI given; 0.96 vs 0.8 disambiguated; agility row 'doesn't repeat reliably'; team-context sentence reworded; agility bullets merged; alt text and captions shortened. Strict count (everything incl. captions, alt text, table) ≤ 2,000.
OPEN
- [x] Outside readers: skipped (unavailable, Dec 8).
- [ ] Re-run the companion notebook on Kaggle with the dataset attached (push failed Dec 3: connection reset).
- [ ] Submission-day links: fresh public notebook, repo (public).
-->

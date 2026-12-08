<!-- DRAFT v6 · Dec 8, 2026 · everything from the title to the bottom line ≤ 2,000 words, counting captions, alt text and the table · numbers of record = companion notebook output (kaggle/build_notebook.py) · image paths are repo-relative; upload to the Kaggle Writeup at submission -->

# What the Sensors Can't See
### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a receiver from BYU ran one of the fastest gauntlets of his class, according to Next Gen Stats: top speed while catching passes across the field. He was drafted in the fifth round and broke the NFL rookie records for catches (105) and receiving yards (1,486). A sensor success story, it seems.

It isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of receivers in this data, and his separation at the throw in the **9th**. He skipped the Combine 40, so his tracked speed came only from position drills, and they flattered him. He ran few deep routes and won with what no drill records: his pre-draft report praised *"near-elite body control in contested situations."*

![Nacua's fastest gauntlet rep (3rd-fastest of 107 receivers) beside his fastest NFL play; his typical game speed is 12th percentile](../outputs/figures/writeup/fig1_nacua.gif)
*Figure 1. Nacua's fastest gauntlet rep (left) and his fastest NFL play (right), with speed traces.*

Every prospect now wears 10 Hz sensors at the Combine, while the agility tests are disappearing: **over half of the prospects in this data have no official 3-cone or short-shuttle time**. If tracking is to replace the stopwatch, teams need to know what it measures, and how it compares with their scouts. Our question: **for which traits should you trust the tracked number, for which your scouts, and for which neither?**

## 2. How we tested it

We combined the competition's Combine tracking (40-yard dash, gauntlet, position drills) and its regular-season tracking and per-play results with public pre-draft reports by Pro Football Network's draft analysts for 218 receivers, defensive backs and pass rushers. We call them "scouts" for short; they are not team scouts. 2023–2025 draft classes, first one to three NFL seasons.

Every movement statement was coded with a fixed codebook (*top speed*, *burst*, *agility*, *get-off*…) as positive, negative or mixed, without looking at any player data: *"lacks the elite second gear"* is top speed, negative. A second coder re-coded 10 random reports per position group, and agreement on the tested traits had to reach 70% before any test ran: receivers 78–88%, pass rushers 100% (nearly all codes positive), defensive backs 75% after failing at 44% and tightening the rules.

Two rules kept us honest. **Reliability first:** a tracked measure must repeat when a player runs the same drill twice in a year. **Pre-registration:** every hypothesis, measure and threshold was committed to our public repository before its test ran (appendix); failures are reported, and anything chosen afterwards is marked † (exploratory).

## 3. Where the sensors shine: top speed

Tracked 40 top speed repeats almost perfectly: a player's two runs correlate at r = 0.99 (1 is perfect agreement), and the tracked peak matches the official 40 time at r = −0.98. It also **carries into games**: among receivers, tracked 40 top speed predicts in-game top speed at r = 0.57 (95% CI 0.42 to 0.70).

Scouts see speed too, or read the 40: their speed language agrees with the sensors at r = 0.52 (0.35 to 0.67).

"Football speed" from the sensors doesn't hold up, though. Gauntlet top speed repeats moderately (0.54) but barely relates to in-game top speed (r = 0.09, Figure 2) or to 40 speed (r = 0.01), and adds nothing detectable beyond the 40 (r = 0.15 holding the 40 fixed, −0.12 to 0.42). Nacua's gauntlet (3rd of the 107 receivers who ran it) said little about his game speed.

![Scatter plots: 40 top speed vs in-game top speed (r = 0.57); gauntlet vs in-game (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)
*Figure 2. Receivers with both drills and enough NFL routes (n = 62).*

**The 40 predicts deep usage†, not yards.** Receivers with faster 40s went on to run more vertical routes (r = 0.29, 0.07 to 0.50)†. But we pre-registered whether speed turns into yards per route run, and it didn't: the 40 gave 0.02, and game speed (measured on untargeted routes, so a catch-and-run can't inflate both) gave −0.27 (−0.49 to −0.00, n = 62; about −0.2† without Nacua). Faster receivers ran more vertical routes† (Figure 3) and were targeted less per route†; with route mix held fixed the link is 0.09†. Deep routes also clear space for teammates, value yards per route misses.

![Scatter: faster receivers run more vertical routes and gain fewer yards per route](../outputs/figures/writeup/fig_speed_production.png)
*Figure 3. Receivers split at the median share of vertical routes.*

## 4. Where scouts may add something: speed the stopwatch misses

Two receivers with the same 40 can play at different speeds. Do scouts notice?

**Possibly, a little.** Holding the tracked 40 fixed, our pre-registered receiver test found scouts' speed judgments predicting in-game top speed at r = 0.25, narrowly inconclusive (−0.01 to 0.50). Part of that is role: receivers scouts call fast run more vertical routes†, and controlling for route mix and slot share lowers it to 0.19†. On deep routes, where everyone can reach top speed, it was 0.26 (0.01 to 0.50)†, a cut we chose after seeing the data.

So we pre-registered a replication on new players: defensive backs covering throws of 15+ yards. Same estimate, 0.26, with a wide interval (−0.13 to 0.58, n = 35). Pooled with the receivers' deep-route estimate: r = 0.26 (0.04 to 0.45)†, and 0.29† with draft slot also held fixed.

![Forest plot: four estimates near r = 0.25; the pre-registered intervals include zero, the exploratory ones exclude it](../outputs/figures/writeup/fig3_scout_speed_forest.png)
*Figure 4. Scouts' speed judgments vs. game top speed beyond the 40 (95% CIs).*

**Suggestive, not proven** (Figure 4): neither primary pre-registered test passed (a secondary defensive-back measure did: 0.36, 0.03 to 0.64), and the pooled estimate is exploratory. It needs more players. Beyond their 40 times, players scouts call fast run about **0.3 mph faster**† on deep plays than those they call slow: roughly half a yard over three seconds at full speed, too little to re-rank a board.

One illustration, not evidence: **Terrion Arnold**'s tracked 40 ranked in the bottom fifth of defensive backs, but scouts liked his speed. On deep throws he plays 1.0 mph faster than his 40 predicts.

## 5. What nobody sees well

**Agility is a blind spot for the sensors.** Compared like with like (same drill, same year, same turn angle), none of the tracked change-of-direction measures we tried reached 0.7 at 10 Hz: only 1–5% of route-drill cut variation comes from the player, and gauntlet and backpedal measures fall short (Figure 5). Faster sampling or better measures might succeed. Scouts' agility grades didn't predict separation either (below).

![Heatmap of repeat reliability by drill and measure; only the 40's top speed reaches 0.7](../outputs/figures/writeup/fig5_reliability.png)
*Figure 5. Correlation between a player's two attempts at a drill in the same Combine year.*

**Early-career separation is a blind spot for everyone.** Separation is the distance to the nearest defender when the ball is thrown, partly a quarterback-timing stat. Single plays are mostly noise (about 1% is the receiver, after route, depth and coverage), but season averages are stable (0.8) and mostly the receiver's own: the team-season (coaches, quarterback, scheme) accounts for about a sixth (17%, 3 to 35%)†. No pre-draft measure we tested captures it:

- **Sensors:** gauntlet speed didn't (pre-registered).
- **Scouts' agility judgments:** r = 0.08 (−0.15 to 0.28).
- **The other coded traits:** none cleared zero†.

With samples this size, we can rule out strong pre-draft predictors, not weak ones. Nor did separation show an early payoff: on untargeted routes, no detectable relation to yards per route (r = −0.10, −0.33 to 0.17, pre-registered).

**Pass-rush get-off is mostly hidden before the draft.** Get-off is how quickly a rusher moves after the snap (about one second); pressure is a recorded pressure, hurry or sack. A season's get-off average is highly repeatable (0.96), and quicker rushers see more pressure: r = 0.36 (0.15 to 0.55, n = 69)†, and 0.50 (0.29 to 0.66)† comparing edge with edge and interior with interior. Each 0.1 s quicker goes with about a sixth more pressure (+1.5 points on a 9.4% rate)†. About a third of a rusher's level (32%, 19 to 49%)† goes with his team-season, plausibly coaching and alignment. Before the draft (Figure 6):

- **The official 10-yard split (stopwatch):** r = 0.23 as pre-registered (−0.01 to 0.45), narrowly failing; 0.36 (0.10 to 0.58) adjusting for alignment, also pre-registered.
- **Tracked burst** added nothing detectable beyond the split (r = 0.04, −0.28 to 0.32).
- **Scouts' get-off grades** showed no relation (n = 41), with little to work with: two-thirds are positive and only 3 of 57 critical.

![Forest plot: only the alignment-adjusted 10-yard split shows a link to in-game get-off; quicker get-off goes with more pressure](../outputs/figures/writeup/fig_getoff.png)
*Figure 6. Pre-draft predictors of in-game get-off, and get-off vs. pressure (95% CIs).*

## 6. A trust guide

| Trait | Trust the sensors? | Trust the scouts? | What to do |
|---|---|---|---|
| **Top speed** | ✅ Yes: near-perfect, carries into games | ⚠️ Mostly echo the 40 | Trust the 40, not the gauntlet; it predicts deep usage†, not yards |
| **Game speed beyond the 40** | ❌ No detectable gain | ⚠️ Maybe: ~0.3 mph† | Test your own scouts' speed notes against game speed |
| **Agility / change of direction** | ❌ No: none of ours reached 0.7 at 10 Hz | ❓ Only source; didn't predict separation | Don't build tracked agility scores from these drills |
| **Early-career separation** | ❌ No detectable predictor | ❌ No detectable predictor | Measure it in-season, not from the Combine |
| **Pass-rush get-off** | ❌ No: tracked burst adds nothing detectable | ❓ Untestable: grades mostly positive | Use the stopwatch split, modestly; then measure in-season within the same front |

*Table 1. The trust guide.*

**In practice**, for a personnel department:

1. **Draft week:** keep the 40 (its tracked peak is the same number), and drop drill speeds and tracked agility composites from the athletic profile.
2. **Draft week:** test your own scouts' speed notes the same way. Public analysts' notes hint at about 0.3 mph† beyond the 40; team scouts see more film. A note contradicting the 40 is a reason to re-watch deep reps.
3. **In season, and for other teams' young players:** switch to NFL tracking as soon as the snaps arrive. A rusher's get-off average reaches reliability 0.8 after about 80 snaps†, best compared within the same front; a receiver's separation reaches 0.7 after about 200 routes†.

## 7. Limits

- **Samples** of 31–86 players per test: only moderate-to-large effects are detectable.
- **One public outlet, not team scouts**, who may also read pro-day times. Receiver results held using one writer's reports alone.
- **Survivors only:** every game test uses players who earned NFL snaps, so the nulls may not hold across a whole draft class.
- **Early careers only** (at most three seasons); a defensive back's deep speed also depends on whom he covers.
- **Correlational throughout.** Draft slot partly reflects scouts' views; we control for it where it matters. With team-season context controlled, every scouting and stopwatch estimate kept its sign and moved by 0.07 or less†.

## 8. The bottom line

Combine tracking measures one thing well: top speed, which predicts a receiver's deep usage†, not his yards. It hasn't replaced the scout: scouts may see a little speed the stopwatch misses, and are the only source on agility, though their grades didn't predict separation. For separation nothing before the draft works, and for get-off only the stopwatch split, modestly; NFL tracking should take over within weeks. Nacua's gauntlet promised speed; his games delivered what no Combine sensor measures. Trust each source only for what it can see.

---

## Appendix (not counted toward limits)

- **Companion notebook** (reproduces every number and figure from the competition files in a few minutes): [TODO at submission: link to the fresh public notebook].
- **Scouting-tag dataset** (codes only, no report text, keyed by `nfl_id`; publishing approved by the host in discussion 761886): <https://www.kaggle.com/datasets/titolee/bdb-2027-scouting-report-trait-codes>.
- **Repository and pre-registration log:** github.com/tleadon/NFLBigDataBowl2027 (public at submission).
  - `HYPOTHESES.md` records every amendment, agreement gate and result, pass or fail, with dates.
  - Key pre-registration commits: `10d9bde` (Oct 8, scouts vs. sensors), `76645c5` (Oct 14, DB replication), `50fffb4` (Nov 25, pass-rush scouting), `3f174c6` (Dec 8, production).
  - Notebooks `01`–`07` hold the full analyses.
- **† Exploratory results** (run after the confirmatory tests, logged in `HYPOTHESES.md`): the WR deep-route cut and the pooled estimate, the route-mix and slot-share control (0.19), the draft-slot robustness check (0.29), the 0.3 mph effect size, get-off → pressure, the team-season shares, the in-season snap counts (Spearman–Brown from per-snap reliability), the team-context re-runs (Amendment 6, T3), the single-trait separation tests, the production diagnostics, and the second-panel checks (40 → vertical-route share; get-off → pressure with edge vs. interior held fixed, and its pressure-rate slope).
- **Coder agreement (Cohen's κ):** receivers 0.61–0.71; defensive backs 0.57 on the fresh sample; pass rushers 1.00 on 8 shared codes, though nearly every code was positive.
- **Production** (Amendment 7, pre-registered Dec 8, commit `3f174c6`): yards per route run for 62 WRs (≥ 100 routes; split-half reliability 0.84). Untargeted-route top speed r = −0.27 [−0.49, −0.00], separation −0.10 [−0.33, 0.17], tracked 40 0.02 [−0.22, 0.25] (n = 56): all fail. Pre-registered draft-slot robustness: −0.29 [−0.52, 0.00], −0.02, −0.06. Slopes: −0.25 yards per route per mph; −0.22 per yard of separation. Secondary, deep-route speed: −0.20 [−0.44, 0.04]. Diagnostics fixed before running: speed relates to fewer targets per route (−0.32), not fewer yards per target (−0.07); with vertical-route share held fixed, 0.09 [−0.15, 0.33]; with targets per route held fixed, 0.00; a pre-throw speed measure −0.16 [−0.40, 0.11] (0.21 with route mix held fixed). A pre-throw speed measure using every route agrees with the untargeted one at r = 0.98, so selecting untargeted routes isn't the cause. Reviewer checks (defined before running): without Nacua −0.20 [−0.44, 0.05]; Spearman −0.21; slot share held fixed −0.25 (alignment doesn't explain it); slot and route mix held fixed 0.12; at ≥ 50 routes −0.20.
- **Team-season context** (Amendment 6, committed before analysis Dec 3, exploratory by its own status line; results Dec 4): crossed random effects (player + team-season), using teammates and the few players who changed teams. The pre-registered team-season bootstrap gave unusable intervals and was replaced by a parametric bootstrap; the deviation was logged before the replacement ran.
- **Tests not shown in the body:**
  - Pre-registered, failed: tracked burst vs. pressure beyond pick, weight and split (D2, −0.12 [−0.36, 0.16]); DB negative speed notes vs. the rest (V2, −0.33 mph [−0.91, 0.25], 12 vs. 23); scout get-off beyond the split and weight (G2, −0.18 [−0.54, 0.31], n = 31) and vs. pressure (G3, −0.02 [−0.46, 0.41], n = 31).
  - Pre-registered secondary DB measure (all coverage snaps): scout speed beyond the 40, 0.36 [0.03, 0.64], n = 37, the only full-sample test of scout speed beyond the 40 whose interval excludes zero; V1 (deep throws) was primary.
  - Pass-rush scouting robustness (pre-registered): listed-position adjustment −0.04, single rater −0.05.
  - Pre-registered, failed: gauntlet speed vs. separation (S2: out-of-sample error change +0.0001 yd; coefficient +0.02 [−0.03, 0.07]); scout agility vs. separation, controlling for draft slot (K3b, 0.10 [−0.16, 0.32]).
  - An exploratory inverse link between scouts' "bend" grades and pressure, treated as noise (post hoc, appears only with controls, n = 31).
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
- Dec 8 v5, from a five-reviewer panel (football, statistics, viz, editing, fact-check): production reframed as deep usage (+ reviewer checks R1–R3); † marks exploratory results inline; trust-guide cells corrected (split is a stopwatch, scout get-off untestable, scouts echo the 40); tie-breaker advice replaced by 'test your own scouts' notes'; agility argument rests on repeatability, not the 10-yd split; fact fixes (Iosivas 60%, get-off CIs from the notebook, 35–86 players, two-thirds positive); missing pre-registered results added to the appendix; §2 merged into §1; κ to appendix; Nacua close. Figures: old Fig 5 strip plot dropped (0.3 mph now in Fig 4 subtitle); new get-off forest (Fig 6); Fig 2 CIs and bands; Fig 4 pooled marker hollow; heatmap contrast; bigger fonts.
OPEN
- [x] Outside readers: skipped (unavailable, Dec 8).
- [ ] Re-run the companion notebook on Kaggle with the dataset attached (push failed Dec 3: connection reset).
- [ ] Submission-day links: fresh public notebook, repo (public).
-->

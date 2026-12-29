<!-- DRAFT v8 · Dec 18, 2026 · everything from the title to the bottom line ≤ 2,000 words, counting captions, alt text and the table · numbers of record = companion notebook output (kaggle/build_notebook.py) · image paths are repo-relative; upload to the Kaggle Writeup at submission -->

# What the Sensors Can't See

### Scouts, Combine tracking, and which number to trust for which trait

## 1. The fastest man in the gauntlet

At the 2023 Combine, a receiver from BYU ran one of the fastest gauntlets of his class, according to Next Gen Stats: top speed while catching passes across the field. He was drafted in the fifth round and broke the NFL rookie records for catches (105) and receiving yards (1,486). A sensor success story, it seems.

It isn't. Puka Nacua's in-game top speed ranks in the **12th percentile** of receivers in this data, and his separation at the throw in the **9th**. He skipped the Combine 40, so his tracked speed came only from position drills, and they flattered him. He ran few deep routes and won with what no drill records: his pre-draft report praised _"near-elite body control in contested situations."_

![Nacua's fastest gauntlet rep (3rd-fastest of 107 receivers) beside his fastest NFL play; his typical game speed is 12th percentile](../outputs/figures/writeup/fig1_nacua.gif)
_Figure 1. Nacua's fastest gauntlet rep (left) and his fastest NFL play (right), with speed traces._

Every prospect now wears 10 Hz sensors at the Combine, while the agility tests are often skipped: **over half of the prospects in this data have no official 3-cone or short-shuttle time**. If tracking is to replace the stopwatch, teams need to know what it measures, and how it compares with their scouts. Our question: **for which traits should you trust the tracked number, for which your scouts, and for which neither?**

## 2. How we tested it

We combined the competition's Combine tracking (40-yard dash, gauntlet, position drills) and its regular-season tracking and per-play results with public pre-draft reports by Pro Football Network's draft analysts for 218 receivers, defensive backs and pass rushers. We call them "scouts" for short; they are not team scouts. 2023–2025 draft classes, first one to three NFL seasons.

Every movement statement was coded with a fixed codebook (_top speed_, _burst_, _agility_, _get-off_…) as positive, negative or mixed, without looking at any player data: _"lacks the elite second gear"_ is top speed, negative. A second coder re-coded 10 random reports per position group, and agreement on the tested traits had to reach 70% before any test ran: receivers 78–88%, pass rushers 100% (mostly positive codes), defensive backs 75% after failing at 44% and tightening the rules.

Two rules kept us honest. **Reliability first:** we checked how well each tracked measure repeats when a player runs the same drill twice, treating r ≥ 0.7 as good enough to rank players. Our agility measures fell short, so we dropped the agility hypotheses untested. **Pre-registration:** each hypothesis was committed to our repository, with its measures and pass rule, before its test ran (appendix). Failures are reported, and game or scouting results that weren't pre-registered are marked † (exploratory).

## 3. Where the sensors shine: top speed

Tracked 40 top speed is the one Combine measurement that is nearly perfect: a player's two runs agree almost exactly (r = 0.99, where 1 is perfect agreement), and it **carries into games**. Receivers with faster 40s play faster (r = 0.57, Figure 2). Scouts' speed language partly tracks the 40 (r = 0.52); some reports quote Combine numbers.

"Football speed" from the gauntlet doesn't carry over: it barely relates to game speed or to the 40, and adds nothing detectable beyond the 40 (Figure 2). Nacua's 3rd-fastest gauntlet of 107 told teams little.

![Scatter plots: 40 top speed vs in-game top speed (r = 0.57); gauntlet vs in-game (r = 0.09)](../outputs/figures/writeup/fig2_speed_translation.png)
_Figure 2. Receivers with both drills and enough NFL routes (n = 62)._

**The 40 predicts how a receiver is used†, not his yards.** Faster 40s went to receivers who later ran more go, post, corner and wheel routes (r = 0.29)†. But speed didn't turn into yards per route run (pre-registered): the 40 gave 0.02, and game speed was, if anything, negative (−0.27; about −0.2† without Nacua). Role is the likely reason: fast receivers ran more deep routes and were targeted less per route† (Figure 3), and with route mix held fixed the link disappears†. Deep routes also clear space for teammates, value this stat misses.

![Scatter: faster receivers run more vertical routes and gain fewer yards per route](../outputs/figures/writeup/fig_speed_production.png)
_Figure 3. Receivers split at the median share of vertical routes._

## 4. Where scouts may add something: speed the stopwatch misses

Two receivers with the same 40 can play at different speeds. Do scouts notice?

**Possibly, a little.** Beyond the 40, receivers scouts call fast played slightly faster in games, but our pre-registered test fell just short (r = 0.25, Figure 4), and part of it is role†: receivers scouts call fast run more deep routes. On deep routes alone the estimate was the same size†, but we chose that cut after seeing the data, so we pre-registered a replication on new players: defensive backs covering throws of 15+ yards. Same estimate, wider interval. Pooled, the interval excludes zero†.

![Forest plot: four estimates near r = 0.25; the pre-registered intervals include zero, the exploratory ones exclude it](../outputs/figures/writeup/fig3_scout_speed_forest.png)
_Figure 4. Scouts' speed judgments vs. game top speed beyond the 40 (95% CIs)._

**Suggestive, not proven:** neither primary pre-registered test passed (a secondary defensive-back measure did), and the pooled estimate is exploratory. The size: on deep plays, players scouts call fast beat their 40 by about **0.3 mph**† more than those they call slow, roughly half a yard over three seconds. That's enough to flag a prospect for a second look, not to re-rank a board. One illustration, not evidence: Terrion Arnold had a bottom-fifth tracked 40 among defensive backs, a positive scout note, and deep-coverage speed 1.0 mph faster than his 40 predicts.

## 5. What nobody sees well

**Agility is a blind spot for the sensors.** Compared like with like (same drill, same year, same turn angle), none of the tracked change-of-direction measures we tried, from route cuts, the gauntlet or backpedal drills, reached 0.7 at 10 Hz (Figure 5). Faster sampling or better measures might succeed. Scouts' agility grades didn't predict separation either.

![Heatmap of repeat reliability by drill and measure; only the 40's top speed reaches 0.7](../outputs/figures/writeup/fig5_reliability.png)
_Figure 5. Correlation between a player's two attempts at a drill in the same Combine year._

**Neither sensors nor scouts see early-career separation coming.** Separation, the distance to the nearest defender when the ball is thrown, is noisy play to play but stable over a season and mostly the receiver's own: the team-season (coaches, quarterback, scheme) accounts for about a sixth†. The one hint among the things we tested was body weight: heavier receivers got less of it, about 0.12 yards per standard deviation†. Gauntlet speed (pre-registered), scouts' agility grades (r = 0.08) and the other coded traits† showed nothing detectable. With samples this size we can rule out strong predictors, not weak ones. Nor did separation show an early payoff in yards per route (pre-registered, r = −0.10).

**Get-off has the clearest in-game payoff†, and it's mostly hidden before the draft.** Get-off is how quickly a rusher moves after the snap. One second in, a quick edge rusher like Will Anderson is almost half a yard closer to the quarterback than a slower one (Figure 6). Across rushers, quicker get-off goes with more pressure (a recorded pressure, hurry or sack)†: r = 0.50 comparing edge with edge and interior with interior, about a sixth more pressure per 0.1 s quicker. A season's get-off is highly repeatable, though about a third of it goes with the team-season†, plausibly coaching and alignment.

![Two lanes: one second after the snap, Anderson (get-off 0.80 s, 18% pressure) is 2.3 yards upfield and Booker (0.99 s, 10% pressure) 1.8 yards](../outputs/figures/writeup/fig_getoff_race.png)
_Figure 6. Two edge rushers' median position every 0.1 s after the snap, all regular-season pass rushes._

Before the draft (Figure 7), only the stopwatch's 10-yard split shows a link, and only in our pre-registered check that adjusts for alignment. Tracked burst adds nothing detectable, and scouts' get-off grades showed no link: two-thirds are positive and only 3 of 57 critical. Teams do know something, though: earlier picks went on to pressure more†.

![Forest plot: only the alignment-adjusted 10-yard split shows a link to in-game get-off; quicker get-off goes with more pressure](../outputs/figures/writeup/fig_getoff.png)
_Figure 7. Pre-draft predictors of in-game get-off, and get-off vs. pressure (95% CIs)._

## 6. A trust guide

| Trait                             | Trust the sensors?                                     | Trust the scouts?                             | What to do                                                                      |
| --------------------------------- | ------------------------------------------------------ | --------------------------------------------- | ------------------------------------------------------------------------------- |
| **Top speed**                     | ✅ Yes: near-perfect, carries into games for receivers | ⚠️ Partly: tracks the 40                      | Trust the 40, not the gauntlet; it predicts deep usage†, not yards              |
| **Game speed beyond the 40**      | ❌ No detectable gain                                  | ⚠️ Maybe: ~0.3 mph†                           | Test your own scouts' speed notes against game speed                            |
| **Agility / change of direction** | ❌ No: none of ours reached 0.7 at equal turn angle    | ❓ Unproven: didn't predict separation        | Don't build tracked agility scores from these drills                            |
| **Early-career separation**       | ❌ No detectable link                                  | ❌ No detectable link                         | Measure it in-season; before the draft, only weight gave a hint†                |
| **Pass-rush get-off**             | ❌ No: tracked burst adds nothing detectable           | ❌ No detectable link: grades mostly positive | Use the stopwatch split, modestly; then measure in-season within the same front |

_Table 1. The trust guide._

![Draft-week card for Andrei Iosivas: trust the 40, ignore the gauntlet, film only for agility; his deep speed later came in 0.6 mph below his 40's prediction, as the scouts' note suggested](../outputs/figures/writeup/fig_draft_card.png)
_Figure 8. The trust guide as a draft-week card. An illustration chosen after the fact, not a test: the speed flag held, the deep role didn't come._

**In practice**, for a personnel department:

1. **Draft week:** keep the 40 (its tracked peak is the same number), and drop gauntlet speed and tracked agility composites from the athletic profile.
2. **Draft week:** test your own scouts' speed notes the same way. Public analysts' notes hint at about 0.3 mph† beyond the 40; team scouts see more film. A note contradicting the 40 is a reason to re-watch deep reps (Figure 8).
3. **In season, and for other teams' young players:** switch to NFL tracking as soon as the snaps arrive. A rusher's get-off average reaches reliability 0.8 after about 80 snaps†, best compared within the same front; a receiver's separation reaches 0.7 after about 200 routes†.

## 7. Limits

- **Samples** of 31–86 players per test: only moderate-to-large effects are detectable.
- **One public outlet, not team scouts**, who may also read pro-day times. Receiver results held using one writer's reports alone.
- **Survivors only:** every game test uses players who earned NFL snaps, so the nulls may not hold across a whole draft class.
- **Early careers only** (at most three seasons); a defensive back's deep speed also depends on whom he covers.
- **Cleaned Combine data:** unusable tracking attempts were removed before release, so repeatability may look slightly better than it is.
- **Correlational throughout.** Draft slot partly reflects scouts' views; we control for it where it matters. With team-season context controlled, all six estimates we re-ran kept their sign and moved by 0.07 or less†.

## 8. The bottom line

Combine tracking measures one thing well: top speed, which predicts a receiver's deep usage†, not his yards. It hasn't replaced the scout: scouts may see a little speed the stopwatch misses, while their agility grades remain unproven. Neither source sees separation coming, and for get-off only the stopwatch split helps, modestly. NFL tracking should take over within weeks for get-off, and later for separation. Nacua's gauntlet promised speed; his games delivered what no Combine sensor measures. Trust each source only for what it can see.

---

## Appendix (not counted toward limits)

- **Companion notebook** (reproduces the main results and Figures 2–8 from the competition files; Figure 1 comes from `src/animate.py`, and a few supporting results live in the repository's notebooks and log): <https://www.kaggle.com/code/titolee/what-the-sensors-can-t-see-companion-notebook>.
- **Scouting-tag dataset** (codes only, no report text, keyed by `nfl_id`; publishing approved by the host in discussion 761886): <https://www.kaggle.com/datasets/titolee/bdb-2027-scouting-report-trait-codes>.
- **Repository and pre-registration log:** <https://github.com/tleadon/NFLBigDataBowl2027>.
  - `HYPOTHESES.md` records every amendment, agreement gate and result, pass or fail, with dates.
  - Key pre-registration commits: `10d9bde` (Oct 8, scouts vs. sensors), `76645c5` (Oct 14, DB replication), `50fffb4` (Nov 25, pass-rush scouting), `3f174c6` (Dec 8, production).
  - Notebooks `01`–`07` hold the full analyses.
- **Intervals for numbers the body gives without one** (95%, players resampled): 40 → in-game top speed 0.57 [0.42, 0.70]; scouts' speed language ↔ 40 0.52 [0.35, 0.67]; gauntlet beyond the 40 0.15 [−0.12, 0.42]; 40 → vertical-route share 0.29 [0.07, 0.50]; game speed → yards per route −0.27 [−0.49, −0.00]; route mix held fixed 0.09 [−0.15, 0.33]; scout speed beyond the 40 (receivers, all routes) 0.25 [−0.01, 0.50], deep routes 0.26 [0.01, 0.50], defensive backs 0.26 [−0.13, 0.58], pooled 0.26 [0.04, 0.45], secondary defensive-back measure 0.36 [0.03, 0.64]; separation team-season share 17% [3, 35]; scouts' agility → separation 0.08 [−0.15, 0.28]; separation → yards per route −0.10 [−0.33, 0.17]; get-off → pressure 0.36 [0.15, 0.55], edge vs. interior held fixed 0.50 [0.29, 0.66]; get-off team-season share 32% [19, 49]; 10-yard split → get-off 0.23 [−0.01, 0.45], alignment-adjusted 0.36 [0.10, 0.58]; tracked burst beyond the split 0.04 [−0.28, 0.32]. Pressure-rate slope: +1.5 points per 0.1 s quicker get-off on a 9.4% mean rate.
- **Retired hypotheses:** H1, H1b, H2 and H3 (drill-derived agility) were dropped untested on Oct 8, when the agility measures failed the reliability check. The 0.7 guide was set in notebook 02, not pre-registered. Two-run averages are higher, and gauntlet turn time reaches 0.82 before equalizing turn angle but about 0.3 after.
- **Draft slot and pressure†** (notebook 04, October): −0.011 in pressure rate per log unit of pick [−0.022, −0.001], controlling for burst, weight and the 10-yard split.
- **The 0.3 mph effect†** has no interval of its own; the nearest pre-registered comparison (V2, below) is wide and includes zero.
- **Weight and separation†** (notebook 03, October): −0.12 yards of separation per standard deviation of weight [−0.17, −0.08], from the context model used for the pre-registered gauntlet test, where weight was a control.
- **† Exploratory results** (run after the confirmatory tests, logged in `HYPOTHESES.md` or the notebooks): the WR deep-route cut and the pooled estimate, the route-mix and slot-share control (0.19), the draft-slot robustness check (0.29), the 0.3 mph effect size, get-off → pressure, the team-season shares, the in-season snap counts (Spearman–Brown from per-snap reliability), the team-context re-runs (Amendment 6, T3), the single-trait separation tests, the production diagnostics, the Figure 6 rushers (chosen as a clear quick/slow pair among edge rushers with 300+ snaps), and the second-panel checks (40 → vertical-route share; get-off → pressure with edge vs. interior held fixed, and its pressure-rate slope).
- **Coder agreement (Cohen's κ):** receivers 0.61–0.71; defensive backs 0.57 on the fresh sample; pass rushers 1.00 on 8 shared codes (6 positive, 2 mixed).
- **Production** (Amendment 7, pre-registered Dec 8, commit `3f174c6`): yards per route run for 62 WRs (≥ 100 routes; split-half reliability 0.84). Untargeted-route top speed r = −0.27 [−0.49, −0.00], separation −0.10 [−0.33, 0.17], tracked 40 0.02 [−0.22, 0.25] (n = 56): all fail. Pre-registered draft-slot robustness: −0.29 [−0.52, 0.00], −0.02, −0.06. Slopes: −0.25 yards per route per mph; −0.22 per yard of separation. Secondary, deep-route speed: −0.20 [−0.44, 0.04]. Diagnostics fixed before running: with vertical-route share held fixed, 0.09 [−0.15, 0.33]; with targets per route held fixed, 0.00; a pre-throw speed measure −0.16 [−0.40, 0.11]. Added while running them: speed relates to fewer targets per route (−0.32), not fewer yards per target (−0.07); the pre-throw measure with route mix held fixed, 0.21 [−0.02, 0.45]. A pre-throw speed measure using every route agrees with the untargeted one at r = 0.98, so selecting untargeted routes isn't the cause. Reviewer checks (defined before running): without Nacua −0.20 [−0.44, 0.05]; Spearman −0.21; slot share held fixed −0.25 (alignment doesn't explain it); slot and route mix held fixed 0.12; at ≥ 50 routes −0.20.
- **Team-season context** (with it held fixed, the deep-route scout estimate is 0.25 [−0.01, 0.49] and the pooled one 0.24 [0.02, 0.44]) (Amendment 6, committed before analysis Dec 3, exploratory by its own status line; results Dec 4): crossed random effects (player + team-season), using teammates and the few players who changed teams. The pre-registered team-season bootstrap gave unusable intervals and was replaced by a parametric bootstrap; the deviation was logged before the replacement ran.
- **Tests not shown in the body:**
  - Pre-registered, failed: tracked burst vs. pressure beyond pick, weight and split (D2, −0.12 [−0.36, 0.16]); DB negative speed notes vs. the rest (V2, −0.33 mph [−0.91, 0.25], 12 vs. 23); scout get-off beyond the split and weight (G2, −0.18 [−0.54, 0.31], n = 31) and vs. pressure (G3, −0.02 [−0.46, 0.41], n = 31).
  - Pre-registered secondary DB measure (all coverage snaps): scout speed beyond the 40, 0.36 [0.03, 0.64], n = 37, the only pre-registered full-sample test of scout speed beyond the 40 whose interval excludes zero; V1 (deep throws) was primary.
  - Pass-rush scouting robustness (pre-registered): listed-position adjustment −0.04, single rater −0.05.
  - Pre-registered, failed: gauntlet speed vs. separation (S2: out-of-sample error change +0.0001 yd; coefficient +0.02 [−0.03, 0.07]); scout agility vs. separation, controlling for draft slot (K3b, 0.10 [−0.16, 0.32]).
  - An exploratory inverse link between scouts' "bend" grades and pressure, treated as noise (post hoc, appears only with controls, n = 31).
- **External data:** Pro Football Network pre-draft reports, accessed in line with its robots.txt. Only trait codes are kept, never report text.
- **Related public work:** [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) (Dariush Afshar) and [What can a scout trust?](https://www.kaggle.com/code/misaeldifocontrera/what-can-a-scout-trust-reliability-and-validity) (Misael Difo Contrera) reach compatible conclusions on tracking reliability and 40 → game speed. Our contribution is the comparison with scouting evaluations.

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

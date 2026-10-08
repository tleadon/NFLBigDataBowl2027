# Research brief — what's been done before

Compiled Oct 8, 2026 from four research passes: past Big Data Bowl winners, Combine-to-NFL literature, cross-sport movement science, and tracking/stats methods. Source links are at the bottom of each section. Items marked *(unverified)* came from secondary sources only.

## TL;DR

1. **Our angle is open.** No published study links Combine *tracking* data to NFL outcomes. NGS has said publicly it needs more draft classes to validate its tracking features. That gap is exactly this competition's prompt.
2. **The opt-out story is real and getting worse.** Reported 2026 Combine participation: ~15% ran the 3-cone, ~19% the short shuttle *(news reports, not official NFL data)*. No one has rigorously modeled opt-outs or recovered agility from position drills. Everyone just drops or imputes.
3. **Traditional tests predict draft slot far better than NFL performance.** Combine tests explain roughly 4–25% of career variance across NFL, NBA, NHL and AFL studies. We should frame success as *translation of a movement trait*, not *predicting careers*.
4. **Sports science already has the tools.** Change-of-direction deficit, in-game acceleration-speed profiles, and deceleration ability are established in soccer and rugby. Nobody has tested whether the *drill* version and the *game* version of the same trait agree.
5. **Winners pick one narrow thing, give it a name, validate it three ways (reliability, out-of-sample, film/face validity), and show one hero visual tying tracking to film.**

## Recommended direction (updated from PLAN.md)

**Drill-derived agility: recover the change-of-direction signal from the position drills everyone runs.**

1. **Build it:** from position-drill tracking, compute cut metrics: entry speed, braking rate, speed retained through the cut, time to re-accelerate, with position-specific drills (WR route tree, DB backpedal-and-transition, OL mirror).
2. **Check it against ground truth:** among players who *did* run the 3-cone/shuttle (WR 44, DL 51, OL 73, DB 33, TE 22), does the drill metric agree with the agility time? This is convergent validity, and no prior work has it.
3. **Check it translates:** compute the same cut metric at in-game route breaks / transitions. Does drill version predict game version?
4. **Check it matters:** does it predict per-play outcomes (WR separation) beyond 40 time, available agility times and draft slot?
5. **Make it usable:** a prospect "movement card" with an agility estimate for every player, including those who skipped the test.

Lead position: **WR**, because `separation_at_pass_forward` exists on nearly every route. Hook: **Puka Nacua** (2023, round 5, pick 177) ran the fastest WR gauntlet speed at his Combine (20.06 mph, per NGS) and is in our data.

**Positioning against existing work:** NGS's "Combine IQ" (2025) already uses tracking top speed, 10-yard speed and acceleration. Our contribution is *change of direction and deceleration*, which they don't publish, plus outcome validation, which they say they lack.

## 1. Past Big Data Bowl winners

| Year | Theme | Winner | Core idea |
|---|---|---|---|
| 2019 | Passing (open) | "Routes to Success" (SFU); "RouteNet" (Sterken) | Route clustering valued by EP; CNN route classifier |
| 2020 | Rushing yards (leaderboard) | The Zoo | Yards prediction, became an NGS stat |
| 2021 | Pass coverage | Peng et al. | Man/zone labels + HMM zone assignments + play-outcome models |
| 2022 | Special teams | SFU team, "Math to Find the Path" | Optimal punt-return path per frame; grade returner decisions |
| 2023 | Pass rush/blocking | Toronto undergrads, "Between the Lines" | Continuous pocket pressure → survival analysis (Pocket Life Expectancy) |
| 2024 | Tackling | Chang et al., "Missed Tackle Opportunities" | XGBoost frame-level tackle probability → missed opportunities |
| 2025 | Pre-snap → post-snap | NYU undergrads, "Coverage Tells" | Transformer man/zone; probability swings identify the "tell" |
| 2026 | Ball in the air (Kaggle Writeups format, like 2027) | Ferraz, "Ghostbusters" | Ghost defenders; catch prob. vs baseline; mixed-effects shrinkage; ICC for skill vs noise |

**What winners share**
- One narrow question, one named metric (SLIME, Pocket Life Expectancy, Coverage Tells).
- Model the *process* (frame by frame), then aggregate to players.
- Simple, interpretable core (XGBoost, mixed models, survival) beaten against a baseline. The 2024 winner found neural nets overfit and switched to XGBoost.
- Validation on three levels: technical (held-out weeks, Brier/AUC), stability (split-half r), and football sense (All-Pros rank high; matches charted outcomes; checked on film).
- Honest signal-vs-noise reporting. The 2026 winner's low ICC became a selling point, not a weakness.
- Structure: hook play → definition figure → model → one worked example → player table/scatter → limitations → appendix. Word/figure count stamp at the end (2025: "word count 1992, figure count 8").

**What judges and hosts say**
- Lopez: "Keep things simple… Pick something small." More football context is better; mixed football + coding teams tend to win.
- NFL tips: don't try to solve all of football; charts readable without zooming; don't overstate; spelling and grammar count; memorable title.
- Tom Bliss (Kaggle forum): judges won't explore dashboards, so no key finding should live only in one. Embedded game GIFs are fine.
- Ron Yurko (CMU, not a judge): common mistakes are accuracy without base rates, no simple-model baseline, no uncertainty. What separates the best is *what you do with the model output*.
- Matt Chang (2024 winner): stop technical work 2 weeks before the deadline; every figure readable in seconds; "one good exemplary play is infinitely more valuable than a big table"; be humble, judges know football better than you.

Sources: [2026 winner](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/ghostbusters-back-off-man-im-a-data-scientist) · [2025 winner](https://www.kaggle.com/code/smitbajaj/exposing-coverage-tells-in-the-presnap) · [2025 Lopez/Bliss thread](https://www.kaggle.com/competitions/nfl-big-data-bowl-2025/discussion/539921) · [2024 winner](https://www.kaggle.com/code/matthewpchang/uncovering-missed-tackle-opportunities) · [2024 winner's lessons](https://medium.com/@mpchang17/my-team-won-the-2024-big-data-bowl-ca9f668d011d) · [2023 winner](https://www.kaggle.com/code/hassaaninayatali/between-the-lines-how-do-we-measure-pressure) · [STRAIN](https://arxiv.org/abs/2305.10262) · [Yurko on BDB 2025](https://statthinksportsanalytics.substack.com/p/thoughts-on-big-data-bowl-2025) · [NFL tips](https://aws.amazon.com/sports/nfl-big-data-bowl/) · [Past recaps (archive)](https://web.archive.org/web/2024/https://operations.nfl.com/gameday/analytics/big-data-bowl/past-big-data-bowl-recaps/)

## 2. Does the Combine predict NFL performance?

**Well known (so not novel for us):**
- Tests predict draft slot more than NFL performance (Robbins 2010; Kevin Cole; Sports Info Solutions).
- Kuzmits & Adams (2008): only 40 time for RBs predicted performance.
- 40 time matters most for RB/TE/CB; weight-adjusted speed beats raw speed; WR and S testing is weakly predictive (SumerSports).
- "10-yard split predicts pass rush" is folklore without a rigorous controlled study.
- Composites exist: RAS (drops missing tests), SPARQ, NGS draft model (XGBoost; non-testers get an estimated athleticism score), SackSEER explosion index.
- NGS publishes tracking *leaderboards* (top drill speeds) but no outcome validation.

**Pitfalls others hit:**
- **Draft capital drives playing time.** Keefer (2017) shows higher-paid picks get more starts at equal productivity. Snaps measure team belief as much as ability → use per-play efficiency and control for pick.
- Outcomes vary across studies (AV, snaps, PFF grades), so results aren't comparable.
- Many tests × positions × outcomes with no multiple-testing correction.
- Opt-outs treated as random. They're not: a mix of scheduling (agility drills now run last, hours after position drills) and strategic skipping by top prospects.

**Openings:** validate tracking features against outcomes; recover agility from position drills; treat opt-out as information; residual value beyond draft capital; use NGS per-play outcomes instead of AV/snaps.

Sources: [Kuzmits & Adams](https://ngdc.cncb.ac.cn/openlb/publication/OLB-PM-18841077) · [Robbins 2010](https://www.bisp-surf.de/Record/PU201104003890) · [Vincent et al. 2019](https://digitalcommons.uri.edu/kinesiology_facpubs/89) · [Szekely et al. 2023](https://arxiv.org/abs/2303.05774) · [NGS Combine dashboard (AWS)](https://aws.amazon.com/blogs/media/beyond-the-stopwatch-inside-the-nfls-new-interactive-combine-dashboard/) · [SumerSports by position](https://sumersports.com/the-zone/nfl-combine-by-position-how-do-the-40-yard-dash-and-other-drills-predict-nfl-success) · [Research summary](https://www.thefantasyfootballers.com/analysis/2025-nfl-combine-a-summary-of-research-what-matters/) · [Keefer 2017](https://metatoc.com/papers/63649-the-sunk-cost-fallacy-in-the-national-football-league-salary-cap-value-and-playing-time) · [Participation decline](https://www.acmepackingcompany.com/green-bay-packers-draft/79873/nfl-combine-participation-rate-keeps-dropping-especially-agility-drills)

## 3. Other sports and sports science

**Concepts to borrow**
- **COD deficit** (Nimphius 2016): agility time minus sprint time isolates turning from straight-line speed. Caveat: difference scores are noisy (typical error 7–12%).
- **Angle-velocity trade-off** (Dos'Santos 2018): faster entry makes sharp cuts harder, so model cut quality as a function of entry speed *and* angle.
- **In-situ acceleration-speed profile** (Morin 2021; Clavel 2023; Miguens 2024): take max acceleration per speed bin from all game frames and fit a line → max acceleration (A0) and max speed (S0). Reliable without dedicated testing ("testing players without testing them").
- **Deceleration ability** (Harper): high-intensity braking is as frequent as acceleration in team sports and is under-measured.
- **Reactive vs pre-planned agility** (Sheppard & Young; Gabbett): share <50% of variance. Combine drills are pre-planned and games are reactive, so expect a ceiling on translation. That's a useful honest limitation, and the residual may be interesting in itself.

**Cross-sport results:** NBA Combine agility/sprint barely explains rookie production; NHL Combine tests are "generally not predictive" long-term; AFL Combine explains ~4% of games played, with draft order explaining far more. Lesson: always control for draft slot.

**MLB Statcast ideas:**
- *Sprint Speed* averages the top 2/3 of qualified "competitive" runs, a template for robust in-game top speed.
- Outfielder *Jump* splits into reaction (first 1.5 s), burst (next 1.5 s) and route efficiency. A template for DL get-off or DB closing.

**Metric ideas mapped to positions**

| Metric | How to compute (10 Hz) | Fits |
|---|---|---|
| Acceleration-speed profile (A0, S0) | Max signed acceleration per 0.2 yd/s speed bin, linear fit; drill vs game | All skill, TE |
| Deceleration-speed profile | Max braking per entry-speed bin | CB, S, WR |
| Speed retention through a cut | Detect heading change ≥ θ within ~0.5 s; min speed ÷ entry speed; time to re-accelerate | WR, CB |
| Player angle-velocity curve | Fit retention vs cut angle and entry speed; compare at 45°/90°/180° | WR, CB |
| Curved-running limit | Lateral accel = speed² × curvature; upper envelope per speed | WR, edge rushers bending |
| Get-off decomposition | Reaction / burst / route-efficiency windows after snap | DL, OL set |
| Backpedal and shuffle capacity | Speed while orientation vs direction differ ~180° / ~90°; transition time | DB, OL mirror |
| Reactive gap | Game cut metric minus drill-predicted value | WR, CB |

Sources: [Nimphius 2016](https://ro.ecu.edu.au/ecuworkspost2013/2635) · [Dos'Santos](https://salford-repository.worktribe.com/output/1378901/the-effect-of-angle-and-velocity-on-change-of-direction-biomechanics-an-angle-velocity-trade-off) · [Morin in-situ profile](https://lida.sport-iat.de/ta/Record/4070585?lng=en) · [Miguens 2024 rugby](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10784250/) · [Harper ADA](https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2024.1384476/full) · [Reactive vs planned agility](https://www.jssm.org/jssm-09-445.xml-Fulltext) · [AFL, Gogos 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7299322/) · [NBA, Cui 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7601684/) · [Statcast Jump](https://www.mlb.com/glossary/statcast/jump) · [Statcast Sprint Speed](https://www.mlb.com/glossary/statcast/sprint-speed) · [NFL directional-change model](https://arxiv.org/pdf/2507.06122)

## 4. Methods checklist

**Data processing**
- **`a` in our data is unsigned (min 0 in both combine and game tracking) and barely tracks speed change in games.** All braking/acceleration metrics must be computed from smoothed speed or velocity, not from `a`. *(Verified on our data, Oct 8.)*
- Smooth x/y before differentiating: Savitzky–Golay, window 5–9 frames, polyorder 2 (`scipy.signal.savgol_filter(..., deriv=1, delta=0.1)`). Check smoothed speed vs provided `s` (r > 0.95), and show results hold for ±2 frames of window.
- NGS angles: 0° = +y, clockwise → `vx = s·sin(dir)`, `vy = s·cos(dir)`. Standardize play direction.
- Cut detection: unwrap heading, flag heading change > 30–45° over 0.3–0.5 s at a local speed minimum. Advanced: `ruptures` changepoints.
- Align drill attempts on movement onset (speed > 0.5 yd/s) or the turn point, not clock time.
- Reusable code: [ngscleanR](https://github.com/guga31bb/ngscleanR) (port logic), [sportypy](https://github.com/sportsdataverse/sportypy) (field plots), [ruptures](https://github.com/deepcharles/ruptures).

**Reliability first**
- Drill: ICC from `feature ~ 1 + (1|player)` where repeat attempts exist.
- Game: split-half + Spearman–Brown, repeated random splits; stabilization point M (reliability at n plays = n / (n + M)).
- Use the stability / discrimination / independence vocabulary (Franks et al. 2016, ["Meta-analytics"](https://arxiv.org/abs/1609.09830)).
- Report raw and disattenuated correlations.

**Estimation**
- Per-play continuous outcomes: mixed model with play context, e.g. `separation ~ route + depth + coverage + (1|player)`; the player's random effect is the shrunk skill.
- Rates: beta-binomial empirical Bayes.
- Pool across positions hierarchically when n per group is ~65.
- Tools: statsmodels `MixedLM`, [bambi](https://bambinos.github.io/bambi/), pingouin (ICC).

**Inference**
- Incremental validity via nested models: M0 = log(pick) + weight + 40 time; M1 = M0 + drill metric. Report ΔR², LRT, CV ΔRMSE, bootstrap CI **resampling players, not plays**.
- Validate leave-one-draft-class-out.
- Selection into the analyzable sample: inverse-probability weighting; robustness at a lower play threshold.
- Opt-outs: multiple imputation with pick in the imputer + sensitivity shift.
- **Power:** with n ≈ 62, 80% power only detects |r| ≥ ~0.35. Say so, show intervals, and pool across positions where possible.
- Pre-register primary hypotheses (dated commit) and apply Benjamini–Hochberg to exploratory tests. Report nulls.

**Communicating**
- Player cards with shrunk estimate + 80% interval + percentile within position.
- One plain-English effect size ("+1 SD in braking ≈ +0.3 yd separation").
- "Same draft slot, different movement profile" comparison.
- Humble framing (Brill, Yurko & Wyner, ["Analytics, have some humility"](https://arxiv.org/abs/2311.03490)).

## Still unverified
- Exact 2026 Combine participation numbers (news reports only).
- Several papers seen only via summaries: Hedlund 2018, Teramoto 2016, Ryan et al. (2024 rookies), the WPI Combine-tracking project.
- Reported orientation-field quirks in older BDB datasets. **Check `o − dir` distributions in our data before using orientation.**

# Competition landscape

What other competitors are doing and what the hosts have clarified. Checked Oct 8, 2026 (two days after launch). Recheck every week or two: novelty is scored, so we need to know what's already public.

## Update 2026-12-29

Scheduled run (the Dec 28 slot ran on Dec 29). Checked against the locked direction: scouts' pre-draft notes vs. sensor and game speed (`OUTLINE.md`, writeup v8), plus its supporting findings (40 → game speed and deep usage, weight → separation, get-off → pressure).

### New host clarifications

| Topic | Answer | Source |
|---|---|---|
| Null results (restated) | "There is no requirement to find a statistically significant relationship." Stats and visualizations from the data may go in the writeup/notebook without any disclosure | Tom Bliss, [772111](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/772111) |
| **Notebook requirement** | "The Kaggle notebook is **not required**, but can include code for your submission." Format reference: last year's winners page. This contradicts our assumed pass/fail gate; attaching the notebook still costs nothing | Tom Bliss, [771615](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/771615) |
| **Attached content goes public** | A private derived dataset may be attached to the notebook, but **all Kaggle content attached to the writeup/notebook becomes public at the deadline** so judges can review it | Addison Howard, [764828](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/764828) |
| Derived player-level records (was open on Nov 24) | Derived outcomes linked to `nfl_id`, saved predictions and model parameters from the **2027** release are "of course fine". Raw data from earlier BDBs that is no longer public may not be used | Tom Bliss, [760842](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/760842) |
| Derived data timing | Aggregated or transformed data built from competition or other free/public data doesn't need to be made public before the Jan 6 deadline | Tom Bliss, [773092](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/773092) |
| Historical data | No restriction on the timeline of outside data, as long as it is public/free and the submission focuses on the 2027 tracking data (points to 759641) | Tom Bliss, [773370](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/773370) |
| Missing Combine attempts | Attempts with poor or unusable tracking were left out of the release, which explains why most position drills have one attempt | Tom Bliss, [762970](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/762970) |
| Writeup template | The default Kaggle template (Inspiration, What it does, …) is **not required** | Addison Howard, [767625](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/767625) |

Unanswered: use of broadcast footage clips in a YouTube video ([764179](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/764179)); AI assistants + anonymized movement visualizations ([774165](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/774165), the list shows a Tom Bliss reply that hadn't rendered yet; AI tools were already allowed in 747086). University Track eligibility threads (768007, 764796, 773752) don't affect us.

### New data issues from competitors

- **Combine `dis` is in metres, game `dis` in yards** (no host answer). Summing Combine `dis` over a 40 gives 0.914 × the x/y displacement (1/1.0936). Also: `dir` at near-zero speed is noise, so angular features need a speed floor. ([764565](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/764565)) This conflicts with the earlier "`dis` ≈ squared step" note below. We don't use `dis` either way.
- 2025 `attempt` numbering counts across the whole workout instead of restarting per drill (raised in [762970](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/762970), not answered).

### New notebooks

At least 1,100 public notebooks (the CLI listing ran past 1,100 by run date); **766 run since Dec 3**. New in the top ~20 by votes: *Moneyball at the Combine* (12), *The Transfer Ladder* (11), *Read the Combine Through Body Size* (8). About 30 recently run titles use "scout / tape / film / draft". All read or keyword-checked ones use only competition data.

| Direction | New examples | Overlap with us |
|---|---|---|
| **Draft as a market** | "[Moneyball at the Combine](https://www.kaggle.com/code/iagoreuuus/moneyball-at-the-combine-bdb-2027)" (12 votes, in R): the draft "pays for track speed and misses the first step"; WR route index and DL First-Step Index, surplus = Combine-implied value minus draft price | Close to our "draft slot already prices it" control and get-off finding; no scouting text |
| **Get-off → pressure** | "[The Transfer Ladder](https://www.kaggle.com/code/zhenruiweng/nfl-big-data-bowl-2027-the-transfer-ladder)" (11; 10-yd split ↔ get-off, get-off over expected, 45 FDR-controlled links), "[The collision layer](https://www.kaggle.com/code/zhiruizhao/the-collision-layer-a-pre-registered-2025-test)" (pre-registered 2025 holdout: tracked 10-yd time → pressure, −2.0 pp per SD), "[How Many Snaps Is the Combine Worth?](https://www.kaggle.com/code/hackernesia/how-many-snaps-is-the-combine-worth)", "Trench Arbitrage 10Hz" | Our C2 (get-off → pressure, 0.50 with position fixed) is now a common finding: supporting only, cite them |
| **WR speed / size** | "[Read the Combine Through Body Size](https://www.kaggle.com/code/kevinpolymath/read-the-combine-through-body-size)" (8): +0.67 mph game deep-route speed per Combine mph; heavier WRs play slower than their 40 predicts; speed doesn't predict yards per route; RAS adds nothing beyond tracked speed. "[One Hundred Routes: Tape vs the Combine](https://www.kaggle.com/code/seungyuns/one-hundred-routes-tape-vs-the-combine)" (game speed over expected; routes needed before game data beats the Combine), "Go routes: from Combine speed to NFL depth", "Two Clocks", "18 mph by when" | **Closest to our supporting findings** (40 → game speed, weight effect, speed ≠ yards). "Tape" again means game tracking |
| **Drill traces vs. stopwatch** | "[Two 4.39s and a Draft-Room Trap](https://www.kaggle.com/code/rivenjabbour/two-4-39s-and-a-draft-room-trap)": McConkey vs. Bond (same 40); adding two drill traces cuts rookie vertical-speed error 8.2% but would have cost scouts correct rank calls | Near our gauntlet result ("adds nothing beyond the 40") from a different angle; consistent on ranking, not on forecasting. Worth a sentence if space allows |
| **Calibration / audits** | "[Calibrate Before You Scout](https://www.kaggle.com/code/neemashoja/calibrate-before-you-scout)" (cross-year sensor drift creates false links; 3,454 out-of-sample tests; after calibration, stopwatch and scale carry the signal), "Which Combine Drills Should Scouts Trust", "When Should a Scout Revisit the Wave Drill", "How a Shortened Drill Changes Who Scouts Review" | Supports our per-year centering; "scout" = audience |
| **OL / other** | "Winning the Phone Booth: OL Pass-Pro Physics", "BEI: Combine Braking & WR Separation", "Rookie speed film room audit", many "final submission" / "companion" notebooks | — |

**Our dataset:** `titolee/bdb-2027-scouting-report-trait-codes` has 23 downloads and **no public notebooks using it**. A dataset search for "scouting report", "draft profile", "nfl draft scouting", "prospect report" and "pro football network" finds no other scouting-report dataset. The Writeups tab isn't public to non-participants, so private use can't be checked.

**Overlap alert: none for the core idea.** No new public notebook uses scouting-report text or tests scouts' judgments against sensors. The closest new work hits our *supporting* findings: [Read the Combine Through Body Size](https://www.kaggle.com/code/kevinpolymath/read-the-combine-through-body-size) (40 → deep speed, weight penalty, speed ≠ yards; close to our WR side) and the get-off → pressure cluster ([Transfer Ladder](https://www.kaggle.com/code/zhenruiweng/nfl-big-data-bowl-2027-the-transfer-ladder), [collision layer](https://www.kaggle.com/code/zhiruizhao/the-collision-layer-a-pre-registered-2025-test), [Moneyball](https://www.kaggle.com/code/iagoreuuus/moneyball-at-the-combine-bdb-2027)). The one residual risk: someone downloaded our public tag dataset and builds on it in a private writeup.

### Implications for us

1. Keep the scouting-report lens as the headline; present get-off → pressure and 40 → game speed as confirmations that cite these notebooks, not as findings of our own.
2. **Before attaching anything to the Writeup**, remember it all becomes public at the deadline (764828). Attach only the fresh public notebook and the tag dataset; never the old `what-the-sensors-can-t-see` notebook.
3. The notebook isn't strictly required (771615), but keep it: it supports the Data Science score and the reproducibility claims.
4. Derived player-level files from the 2027 data are explicitly allowed (760842), which settles the question left open on Nov 24.

## Update 2026-12-03

- **Host approved publishing our scouting-tag dataset.** Tom Bliss (Competition Host) answered our three questions in [761886](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/761886) (about Nov 27): "Everything you said is fine to do." That covers a public codes-only dataset keyed by `nfl_id`.
- **Still no overlap with the core idea.** There are 847 public notebooks (191 run since Nov 24). Five new titles mention scouting or "tape" ("The Tape Clock", "Check the Tape", "Tape Exchange Rate", "Combine Tracking: Rookie Scouting Evidence", "What a Fast Forty Tells a Scout"). All five use only the competition data as input, with no external dataset.
- There is still no Kaggle dataset of scouting reports or draft profiles. Searched: "scouting report", "draft profile", "nfl draft scouting", "pro football network", "prospect report".
- Nine notebooks are labelled as writeup companions or submissions.

## Update 2026-11-24

Checked manually: the scheduled task's Nov 17 and Nov 23 runs stopped at tool-permission prompts. Current direction checked against: scouts' pre-draft notes vs. sensor and game speed (Amendments 3–4, `OUTLINE.md`).

### Overlap alert: none for the core idea

- **~700 public notebooks** (up from ~235 on Oct 16; 509 run since then, 214 since Nov 10).
- No public notebook uses scouting-report text: all 17 titles with "scout / grade / film / tape / report" were scanned, and the closest six were read in full.
  - "Scout" means the audience ("[What can a scout trust?](https://www.kaggle.com/code/misaeldifocontrera/what-can-a-scout-trust-reliability-and-validity)", "[NFL Scouts Storybook](https://www.kaggle.com/code/subhanjan33/nfl-scouts-storybook-visual-experience)").
  - "Film" and "tape" mean game tracking ("[The Handoff: rookie film vs the Combine](https://www.kaggle.com/code/rohanmalla/the-handoff-rookie-film-vs-the-combine)", "Indy or Tape?").
- No Kaggle dataset of scouting reports or draft profiles (searched "scouting report", "draft profile", "nfl draft scouting", "pro football network", "prospect report").
- **Close to our supporting findings, not the core:** "[What can a scout trust?](https://www.kaggle.com/code/misaeldifocontrera/what-can-a-scout-trust-reliability-and-validity)" is a writeup companion with a reliability atlas, 40 peak speed → game top speed, and what peak speed adds beyond the 40 time. That overlaps our notebooks 02–03. "[Before you grade game speed](https://www.kaggle.com/code/karel22/before-you-grade-game-speed)" covers game-speed measurement science.

### Where the field is (title keywords; categories overlap)

| Direction | Notebooks | Active since Nov 1 |
|---|---|---|
| Speed / 40 translation | 159 | 82 |
| WR cuts / routes / separation | 118 | 56 |
| Pass rush / DL / edge | 78 | 33 |
| Reliability / audit / data quality | 77 | 29 |
| Draft / value / playing time | 31 | 11 |
| OL / pass protection | 16 | 3 |
| DB / coverage | 15 | 10 |
| Tight ends | 1 | 1 |

21 notebooks are labelled as writeup companions or submissions, so teams are submitting.

### Field-wide trends

- **Pre-registration is now common.** Enough teams posted SHA-256 hashes that Kaggle staff asked them to stop, attributing the trend to agentic coding tools ([759621](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/759621)). Rigor alone no longer differentiates; content has to. Staff-recommended ways to evidence pre-registration: timestamped private notebook versions, **git commit hashes and dates cited in the writeup** (what we have), or a description in the writeup.
- **2026-season out-of-time tests.** Several teams freeze predictions and test them on the ongoing 2026 season. An unofficial nflverse snapshot is on Kaggle (`johncodygersonsespee/nflverse-snapshot-2026-11-20`).
- Another team published a pre-registration dataset for a get-off analysis (`vladimirradev07/bdb-2027-p5-preregistration`).

### New host clarifications

| Topic | Answer | Source |
|---|---|---|
| `a` (acceleration) | **Magnitude, never negative**, measured by the device rather than from changes in speed; it can read 0 while speed changes. Derive signed acceleration from x/y (confirms our notebook 02 approach) | Tom Bliss, [761103](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/761103) |
| In-game top speed as the Gate 1 outcome | **Qualifies**, adjusted for position and context; inconclusive results reported properly also qualify | Tom Bliss, [760644](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/760644) |
| Notebook license | Public Kaggle notebooks are **Apache 2.0** and can't be changed | Addison Howard, [761464](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/761464) |
| External / previous BDB data | Allowed if public and permissively licensed, but **judges focus on submissions that predominantly use the 2027 data as the core** | Tom Bliss, Addison Howard, [759641](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/759641), [760921](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/760921) |
| Pre-registration hashes | Not needed in the forum; judges only read the writeup and notebook | Addison Howard, [759621](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/759621) |

Open: whether derived player-level records may be published in a public notebook ([760842](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/760842)). That matters for publishing our scouting tags.

### Implications for us

1. The scouting-report angle is **still unique**, and the core story is safe on novelty.
2. Our reliability and pre-registration work is now common, so it supports the story but can't headline it.
3. **External-data caution:** the scouting tags are external data. Keep the 2027 tracking data as the core of the story, with scouting reports as the comparison lens.
4. Possible upgrade: a 2026-season out-of-time check, e.g. NGS separation or speed for our receivers via nflverse.

## Update 2026-10-16

Current direction checked against: scouts' pre-draft speed notes vs. sensor and game speed (Amendments 3–4, notebooks 05–06).

### New host clarifications

| Topic | Answer | Source |
|---|---|---|
| **Null results** | **A writeup that tests a specific Combine → game link and finds no meaningful relationship still passes Requirement 1**: "we will not grade based purely off what specific results are found". In-game tracking measures such as **top speed count as game performance**; play outcomes aren't required | Tom Bliss, [749298](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/749298) |
| `player_get_off` reference | Measured from the ball's location at the snap; ball position isn't provided | Tom Bliss, [748114](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748114) |
| Submission form | Submit a Kaggle Writeup with the public notebook attached; a Discussion post isn't a submission | Paul Mooney, [747098](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747098) |
| WR/TE coverage | WR/TE rows exist **only on plays where they ran a route**, so their blocking snaps are absent by design (tracked on ~61% / ~42% of career snaps). "Route ran" = tried to get open for a pass | Tom Bliss, [748491](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748491), [748757](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748757) |
| Unmatched player-play keys | Tracking with no `player_play` row = play killed by a pre-snap penalty. `player_play` row with no tracking = WR/TE who didn't run a route (assume blocking). These are the **only** two causes, same in PRE/REG/POST | Tom Bliss, [747108](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747108), [748757](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748757) |
| BALL frames / 13 missing players | BALL `nfl_id` = the drilling player (data dictionary corrected). The 13 players with no `player_play` rows never took the field; they can be used as an outcome. `lined_up_position` "NA" = pre-snap penalty play | Tom Bliss, [747108](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747108) |
| Row counts | Data-tab row counts removed; the CSVs are the full dataset, no extra filter expected | Tom Bliss, [747584](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747584) |
| `nfl_position` | **Current position as of this season**, not draft position. For draft position use the Combine position in `combine_results.csv` | Tom Bliss, [748531](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748531) |
| Screens | No screen flag. Suggested: `pass_length` ≤ 0, or join nflreadr FTN charting | same |
| Double teams | `pass_rushers_encountered` counts the rusher for **both** blockers | same |
| Pass-rush drill | Bags 4 yd from center each side, second set 4 yd behind, finish cone 7 yd behind center. **Left side = rip, right side = swim.** First/last frame = start/end of drill. No rip/swim mapping per attempt. No video link; YouTube examples only | Tom Bliss, [748656](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748656) |
| Recording boundaries | Recordings start at the beginning of the drill; no event-to-footage mapping | Tom Bliss, [748921](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748921) |
| Judges' notebooks | Judges run notebooks with **Internet on** | Tom Bliss, [748879](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748879) |
| Video | A YouTube video is fine as long as it uses no actual NFL game/Combine film | Tom Bliss, [748776](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748776) |
| Eligibility | Undergrad graduating Dec 2026 may stay on a University Track team (status verified for winners) ([748725](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748725)). AWS employees can take part but can't win prizes ([748716](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748716)). No prediction competition this year ([746521](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/746521)) | Tom Bliss |

Open (no host answer yet): whether `pressure_allowed` is TRUE for both blockers on a double-team ([748531](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748531)); whether a missing `pressure_allowed` / tackle value means "no event" or "not applicable" ([748921](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/748921)); international University Track eligibility ([749037](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/749037)).

### New data issues from competitors

- **LEFT/RIGHT in drill names looks like alignment side, not break direction.** Outside-breaking routes turn toward the named side 74–86% of the time; DAGGER (inside break) turns the other way 75%; curls are mixed. Combine x/y looks like a normal right-handed frame. Not host-confirmed. ([749574](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/749574))
- **Reaction-drill cue timing is unknown** (wave, backpedal-and-react): recordings start at drill start, so the reaction onset can't be located. Same thread; the host answer in 748921 confirms there are no phase annotations.
- **Pressure vs. hurry inconsistencies** (no host answer yet). In one eligible rush sample, all 1,458 non-null `time_to_pressure` values equal `time_to_qb_hurry`, but 22 rows have a hurry time with pressure NA. One sack (game 2024110301, play 835) has both times NA. 87 rows have `time_to_pressure` = 2.5 exactly with `quick_pressure` = FALSE, so "quick" means < 2.5 s. One designed QB run has `blitzing` = TRUE with an empty `pass_result`. ([746678](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/746678)) Our Amendment 2 pressure definition ORs pressure, hurry and sack, so it already counts these rows.
- External pre-draft data is being shared: CFBD college production and RAS percentiles ([747720](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747720)). Hosts point people to nflreadr for context joins.
- **2,497 tracking keys with no `player_play` row and 1,750 the other way** (WR 1,760 / TE 721 / FB 16). Now explained by the host (see table). ([747584](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747584))

### New notebooks (~235 public, up from ~70)

Several new notebooks are labelled "companion / reproducibility notebook for the writeup", so some teams are close to submitting.

| Direction | New examples | Note |
|---|---|---|
| **Pricing the Combine in NFL evidence** (new lane) | "[Worth 44 Snaps: When Film Beats the Combine](https://www.kaggle.com/code/jasonrobinson1/worth-44-snaps-when-film-beats-the-combine)" (DL/EDGE: the pre-draft profile is worth ~44 pass-rush snaps, 42 of them from edge vs. interior; Combine burst adds nothing once the draft profile is known; game burst reliable after 8 snaps), "[Indy or Tape? Pricing a Combine Workout](https://www.kaggle.com/code/olsols4/indy-or-tape-pricing-a-combine-workout)" (Combine prior + game updates for **WR top speed**, "worth eight games", with a deep-route usage adjustment) | "Film" here means **game tracking**, not scouting reports. *Indy or Tape* models the same WR game-top-speed outcome that our K2 uses, with a similar deep-route control |
| **Combine vs. draft slot / playing time** | "[Who Beat Their Combine? 2023-25 Rookies](https://www.kaggle.com/code/dariushafshar/who-beat-their-combine-2023-25-rookies)" (9 votes; draft slot R² 0.53, Combine 0.04, Combine adds +0.005 beyond the draft; team-level section; joins public FTN snap counts), "Speed buys snaps, not scores", "Do Combine Sensors Add Value Beyond the Draft?" | Useful citation for our "draft slot already priced in" control. No scouting text |
| **"Scout" in the title, tracking only** | "[Signal Before Scouting](https://www.kaggle.com/code/pratheekshs/signal-before-scouting-bdb-2027)" (reliability ceilings for 40 → game top speed, DL burst → get-off, WR cuts → separation), "[BDB27 Scouts Guide Combine Tracking](https://www.kaggle.com/code/skontherocks/bdb27-scouts-guide-combine-tracking)", "[Trust Before You Scout](https://www.kaggle.com/code/aido05/trust-before-you-scout-nfl-bdb-2027)", "[Before a Combine Turn Becomes a Scouting Score](https://www.kaggle.com/code/faridjafarlee/before-a-combine-turn-becomes-a-scouting-score)" | Checked: none uses scouting-report text; "scout" means the audience. *Signal Before Scouting* overlaps our S0/notebook 03 (40 → game top speed) |
| **WR cuts / braking** | "[Don't Grade an Unobserved Cut](https://www.kaggle.com/code/jeovaanderson/don-t-grade-an-unobserved-cut-bdb-2027)" (now top 15: whole-route braking doesn't measure the turn; SLANT signal fails under an equal window), "The Combine Can't See the Cut", "Cut Recovery, Put to the Test", "The flying thirty", "Curl Braking", ~15 more | Still the most crowded lane, mostly negative results |
| **Pass rush** | "Bend Before Sacks" (8 votes), "Curved Burst Efficiency", "ABBE", "Stop Signs: 3-cone braking and NFL pressure", "The Two-Yard Clock: 26,623 pass rushes", "First-Step Translation" | Crowded |
| **OL** | "OL plant gap vs pressures allowed", "BDB 2027 OL Flip Time", "A Pull Drill Is Not a Pass Set", "Rookie vs Rookie: Combine Traits in Trench Reps" | Growing |
| **Other** | "Combine Role Audit: DL r −0.63 to −0.02", "BDB27 Join and Leakage Audit Kit", "Who Faced Whom: rookie vs rookie", "Motor Species in the 3-Cone Drill", "Beyond 40-Yards: Acceleration & Longevity" | — |

**Overlap alert: none for the core idea.** No public notebook (checked titles of all ~235, plus a keyword search inside the eight closest) uses scouting-report text or tests scouts' judgments against sensors. The closest is [Indy or Tape?](https://www.kaggle.com/code/olsols4/indy-or-tape-pricing-a-combine-workout): it models WR in-game top speed from Combine tracking with a deep-route adjustment, which is our *baseline* (40 → game top speed), not the scout increment. [Worth 44 Snaps](https://www.kaggle.com/code/jasonrobinson1/worth-44-snaps-when-film-beats-the-combine)' "film vs. Combine" framing is close in wording, so we should avoid "film" for scouting reports in our title.

### Implications for us

0. **Null results are safe under the gate** (749298), and game top speed is an accepted outcome. That matters for the speed tests in notebooks 05–06 (Amendments 3–4) whatever they found. The story still has to carry the Football score.
1. Our WR top-speed and separation measures only see route-running snaps (host-confirmed). That fits our vertical-route measure, but say so in the writeup.
2. `nfl_position` is the **current** position. Amendment 4 picked DBs by position; check whether it used `players.nfl_position` or the Combine position, and report it. Don't change the pre-registered sample after the fact.
3. Cite *Indy or Tape?*, *Signal Before Scouting* and the audit notebook for the 40 → game top speed baseline rather than presenting it as new.
4. Some teams already have reproducible companion notebooks. Judges run notebooks with Internet on, but the public notebook should still read our scouting tags from a derived file rather than scrape PFN at run time (check the PFN terms first).

## Host clarifications (Discussion tab)

| Topic | Answer | Source |
|---|---|---|
| Preseason / postseason plays | **Allowed** as outcomes | Tom Bliss, [746425](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/746425) |
| 2,000-word / 10-figure limits | Apply to the **writeup only**; appendix and notebook don't count | same |
| Finalists who don't travel | Can still win the finalist prize, but not the grand prize. Presentation must be in Indianapolis (travel paid by NFL) | same |
| AI coding assistants | **Allowed** (General Rules §2.6, reasonably accessible and low cost) | Paul Mooney, [747086](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747086) |
| Missing attempt numbers | Data issue for that attempt; it was dropped | Tom Bliss, [747187](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747187) |
| Pressure fields | `time_to_pressure` / `quick_pressure` NA = no pressure; `quick_pressure` = 0 means a pressure that wasn't quick; `player_get_off` NA = never crossed the line (rare); pass plays = `pass_result` not empty | Tom Bliss, [746678](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/746678) |

Our pressure definition in Amendment 2 is consistent with these answers.

## Data notes from other competitors (not yet host-confirmed)

- **2025 Combine tracking is a different export.** In 2023–2024, x sits on a 1/60-yard grid and `s` on a 1/300 yd/s grid; 2025 isn't quantized, and peak drill speeds read ~0.12 yd/s lower. Center drill metrics by (drill, year), which we already do. ([747105](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747105))
- **2024 backpedal-and-transition reps are truncated** before the break, matching our notebook 02 finding. (same thread)
- **BALL frames carry the drilling player's `nfl_id`** (never null, despite the data page). Ball tracking exists for only 54 players (WR/TE), in 551 attempts. ([747108](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/747108))
- `player_play` covers 497 of 510 players and 1,001 of 1,002 games.
- **Combine `dis` is roughly the squared step**, not the step distance. Don't use it. ([dariushafshar notebook](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28))

## Public notebooks (~70 after two days), grouped by direction

| Direction | Examples | Overlap with our work |
|---|---|---|
| **Tracking audits / reliability** | "Combine Tracking Audit: Speed r=0.95, Start r=0.28" (most-voted analysis, very thorough), "Measure Twice", "One Rep Isn't Enough", "Trust the Stopwatch, Audit the Drill", "Measure the Athlete, Not the Drill", "DB Drills Decoded: 2024 Data Trap" | **High.** Our notebook 02 findings are public. |
| **Speed translation** | "Combine vs Game Speed", "Speed Transfer", "Sprint speed and rookie GO routes", "Speed Realization", "Launch Speed", "Reading the 40 by the yard" | **High.** Notebook 03's S0 is likely public. |
| **WR cuts / breaks → separation** | "Receiver Cut Translation", "Cut Recovery and Rookie Separation", "Break-Efficiency Score", "Brake, Then Burst?", "Stop Faster Gain More", ~10 more | Our retired H1–H3 direction; the most crowded area |
| **Pass rush burst / bend** | "Bending the Edge", "The bend and the burst", "The First Second Is a Fingerprint", "Bend ahead burst ahead"; the audit notebook also has DL 10-yd split vs get-off (r = 0.35 holding weight fixed) | **High.** Our notebook 04 |
| **OL pass protection** | "Beyond the 40 – OL Pass Protection", "Relative Mirror Recovery", "OL Wave Drill", "Pull-Speed Trade-Off", "Phase Aligned Pass Sets" | None yet |
| **Other** | "Combine Tracking Usage Not Excellence", "What Is the Combine Worth", "The Drill Sees What the Scale Sees", "Uncovering Draft Sleepers" | — |

The top audit notebook also joins an *external* public dataset of NFL snaps, which is allowed under the rules.

## Implications

1. **Our four notebooks are solid groundwork, but not a differentiated submission.** The reliability map, speed translation and DL burst are all public in some form. We should cite those notebooks rather than compete with them.
2. **The crowded lanes:** reliability audits, WR cuts → separation, 40 → game speed, pass-rush burst.
3. **Uncrowded lanes so far:** player *development* over seasons (the prompt explicitly mentions "position-specific player development protocols"), tight ends, ball tracking (54 players), special teams, how teams *use* players, and interactions between traits (e.g. size × speed) rather than single metrics.

# Glossary & cheat sheet

Two halves: **(1)** the analysis vocabulary we use in this project, explained through your ML background; **(2)** the football terms that show up in the data and the writeup.

---

## Part 1 · Analysis vocabulary

### The big picture: a chain with two ends

Our project is a chain:

```
Combine drill tracking  ──►  a movement measure  ──►  game performance
   (the "drill side")          (our metric)            (the "outcome side")
```

In ML terms from your thesis: the **drill measure is a feature**, and the **game outcome is the label**. RepackDroid had clean features (permissions, API counts, string offset order) and clean labels (repackaged or not). Here, either end can be weak:

| Phrase | What it means | ML analogy |
|---|---|---|
| **Strong drill signal** | The drill measure is a stable trait of the player: run the drill twice, get nearly the same number | A feature with little measurement noise |
| **Weak drill signal** | The measure jumps around between attempts, so one number mostly reflects luck of that rep | A feature that's mostly random noise |
| **Strong outcome (side)** | We have a good, frequent, per-play game measure of the trait we care about | Plenty of clean labels |
| **Weak outcome (side)** | Game data for that position doesn't measure what the drill measures, or only rarely | Sparse or indirect labels |

So when I said **"WR = strong outcomes, weak drill signal"**: receivers have a great label (separation is recorded on nearly every route), but their route-drill cut measures are mostly noise. **"DB = strong drill signal, weak outcomes"** described the backpedal drill before we discovered its signal was an artifact; DBs also have no good per-play label (no "separation allowed"). A finding needs **both ends** to be decent: a noisy feature can't predict even a perfect label.

### Terms

| Term | Plain meaning |
|---|---|
| **Signal vs. noise** | Signal = the part of a number that reflects the player. Noise = the part that's random (that rep, sensor jitter, effort). |
| **Reliability** | How much of a measure is signal. 1 = perfectly repeatable, 0 = pure noise. Rough guide: ≥ 0.7 good, 0.5–0.7 usable with care, < 0.5 mostly noise. |
| **Test-retest** | Measure the same player twice (attempt 1 vs attempt 2) and correlate. The simplest reliability check. |
| **ICC (intraclass correlation)** | Share of total variation that's between players rather than within a player. ICC 0.02 = 2% of the variation is the player, 98% is noise. Used when players have many repeats (e.g. many cuts). |
| **Artifact** | A result created by how the data was collected, not by the players. Example: the backpedal drill looked reliable only because the drill was run differently in 2024. |
| **Within drill and year** | Comparing players only against others who ran the identical drill version in the same year, so format changes can't fake a result. |
| **Smoothing (Savitzky–Golay)** | Fitting small curves through the 10 Hz positions to remove sensor jitter before computing speed and acceleration. |
| **Signed acceleration** | Acceleration with a sign: + speeding up, − braking. The provided `a` column has no sign, so we compute our own. |
| **Peak vs. timing measures** | Peak = the single highest value in a rep (e.g. hardest braking). Fragile, because it depends on one noisy frame. Timing = how long something takes (e.g. time to cover 5 yards). Usually more stable. |
| **Convergent validity** | Does our measure agree with an existing measure of the same thing? (Does drill-derived agility agree with the real 3-cone time?) |
| **Incremental value** | Does our measure add predictive power *beyond* what's already known (40 time, draft slot)? Like an ablation study: model with vs. without the feature. |
| **Confounder** | Something that drives both sides and fakes a relationship. Main one here: **draft position**. High picks are often better athletes *and* get more playing time regardless of how they perform. |
| **Selection bias** | Only some players produce game data (those who get snaps), and who gets snaps isn't random. |
| **Opt-out / missing not at random** | Players choose whether to run the 3-cone and shuttle. If top prospects skip more, the missing times aren't random, and dropping those players biases results. |
| **Shrinkage** | Pulling noisy estimates (e.g. from a player with few plays) toward the group average. Like regularization: it trades a little bias for much less variance. |
| **Mixed model / random effect** | A regression where each player gets their own adjustment, estimated with shrinkage. Lets us use every play while treating "player" as the unit. |
| **Power** | Whether the sample is big enough to detect an effect. With ~60 players we can only reliably detect fairly strong relationships (correlation ≥ ~0.35). |
| **Pre-registration** | Writing hypotheses down *before* testing (our `HYPOTHESES.md`), so we can't unconsciously keep trying things until something looks significant. |
| **Blind metric design** | Designing measures using only drill data, without peeking at the outcomes they're meant to predict. Prevents a form of overfitting. |
| **Leave-one-draft-class-out** | Cross-validation where each fold holds out a whole draft year (2023, 2024 or 2025), so the model is always tested on an unseen class. |

---

## Part 2 · Football terms

### Positions in our data

| Abbrev. | Position | What they do |
|---|---|---|
| **WR** | Wide receiver | Runs routes to get open and catch passes |
| **TE** | Tight end | Hybrid: blocks like a lineman and catches like a receiver |
| **OL**: **T / G / C** | Offensive line: tackle, guard, center | Block. On passes, protect the quarterback ("pass pro"); on runs, open lanes |
| **DL**: **DE / DT / NT** | Defensive line: end, tackle, nose tackle | Attack through the offensive line to stop the run or pressure the QB |
| **EDGE / OLB** | Edge rusher / outside linebacker | Rush the passer from the outside; our cohort groups OLBs with DL |
| **DB**: **CB / FS / SS** | Defensive backs: cornerback, free safety, strong safety | Cover receivers and defend passes. Corners usually cover WRs; safeties play deeper |
| **QB, RB, FB, ILB/MLB** | Quarterback, running back, fullback, inside/middle linebacker | Barely in our data (0–2 players each) |

### Draft and Combine

| Term | Meaning |
|---|---|
| **NFL Scouting Combine** | Annual event in Indianapolis where ~300 draft prospects are measured and tested in front of all 32 teams |
| **Pro day** | A prospect's own testing session at their college, an alternative to Combine testing |
| **Draft round / pick** | The draft has 7 rounds, ~257 picks. Earlier = more highly valued |
| **Draft capital** | How much a team invested in a player (higher pick = more capital). Teams play high picks more, partly to justify the investment |
| **UDFA** | Undrafted free agent: not picked, signed afterward. 127 of our 510 players |
| **Bust** | A high pick who doesn't perform. **Hidden gem / steal**: a late pick who does |
| **Opt out** | Skipping a Combine test (common for the 3-cone and shuttle) |

### Combine tests and drills

| Test / drill | What it is | Measures (traditionally) |
|---|---|---|
| **40-yard dash** | Straight sprint, 40 yards | Top speed and acceleration |
| **10-yard split** | Time for the first 10 yards of the 40 | Burst / first-step quickness |
| **3-cone (L-drill)** | Run around three cones in an L pattern | Change of direction, bending, agility |
| **Short shuttle (5-10-5, pro agility)** | Sprint 5 yards, turn, 10 yards, turn, 5 yards | Lateral quickness, stopping and restarting |
| **Vertical / broad jump** | Standing jump up / forward | Explosive lower-body power |
| **Bench press** | Reps of 225 lb | Upper-body strength-endurance |
| **Position drills** | Position-specific movement drills run by nearly everyone, now tracked at 10 Hz | Football-specific movement; our main data source |
| **Gauntlet (WR/TE/DB)** | Run straight across the field catching passes thrown from both sides, then turn upfield | Speed, hands, controlled running |
| **Route drills (WR/TE)** | Run a scripted route, e.g. slant, curl, comeback | Route running |
| **Backpedal & transition (DB)** | Backpedal, then plant and turn to sprint at an angle | A corner's core coverage movement |
| **Pass-rush / bag drills (DL)** | Explode off the line, bend around bags | Get-off, bend |
| **Mirror drill (OL)** | Shadow a moving coach side to side | Lateral pass-protection footwork |

### Routes (what a receiver runs)

| Route | Shape | Cut |
|---|---|---|
| **Go / fade** | Straight downfield | None, pure speed |
| **Slant** | Quick diagonal across the middle | Small (~45°) |
| **Out / speed out** | Run upfield, break toward the sideline | ~90°; a *speed out* is rounded, keeping speed |
| **Dig / in (dagger)** | Run upfield, break across the middle | ~90° |
| **Curl / hitch** | Run upfield, stop and turn back toward the QB | Sharp (~120–180°) |
| **Comeback** | Run deep, stop and come back toward the sideline | Sharp (~100–180°) |
| **Post / corner / post-corner** | Deep breaks toward the middle (post) or sideline (corner); post-corner fakes one then runs the other | Two breaks |
| **Route tree** | The standard set of routes a receiver must master | |

### In-game concepts (and where they appear in our data)

| Term | Meaning | Our column |
|---|---|---|
| **Snap** | Start of a play (center hands the ball back) | event `ball_snap` |
| **Break / cut** | The moment a receiver changes direction in a route | (we detect it from tracking) |
| **Separation** | Distance between receiver and nearest defender, measured when the ball is thrown. The core receiver skill | `separation_at_pass_forward` |
| **Cushion** | Pre-snap distance between receiver and defender | `cushion` |
| **Target** | A pass thrown to a receiver | `target` |
| **Air yards / YAC** | Yards the ball travels in the air / yards gained after the catch | `pass_length`, `yards_after_catch` |
| **Man vs. zone coverage** | Man: each defender follows a specific receiver. Zone: each defends an area | `team_coverage_man_zone` |
| **Cover 0/1/2/3/4/6** | Coverage shells, named roughly by number of deep defenders | `team_coverage_type` |
| **Pass rush** | Defenders attacking the QB on a pass play | |
| **Get-off** | How quickly a pass rusher moves after the snap | `player_get_off` |
| **Pressure / hurry / sack** | Rusher disrupts the QB / forces a rushed throw / tackles the QB before the throw | `time_to_pressure`, `sack` |
| **Pass protection (pass pro)** | Offensive linemen blocking rushers | `pressure_allowed`, `sack_allowed` |
| **Blitz** | Sending extra rushers beyond the usual four | `blitzing` |
| **Dropback** | QB moving back to throw | `dropback_duration` |
| **Play action** | Fake handoff before a pass | event `play_action` |
| **EPA (expected points added)** | How much a play changed the expected points of the drive. The standard play-value metric | `expected_points_added` |
| **Win probability added** | Change in win chance from a play | `home_team_win_probability_added` |
| **Snaps / games started** | Volume of playing time; heavily driven by draft capital | `career_*_snaps`, `career_games_started` |
| **Pro Bowl / All-Pro** | Annual honors; All-Pro (1st/2nd team) is the more selective | `pro_bowl_original_ballot`, `ap_all_pro_*` |
| **NGS (Next Gen Stats)** | The NFL's tracking-data stats system, which supplies this data | |
| **Preseason / regular season / postseason** | Exhibition games (Aug) / the 17-game season that counts / playoffs. We use regular season only | `season_type` |

### Scouting slang you'll hear

| Phrase | Meaning |
|---|---|
| **Plays fast / plays faster than he times** | Looks quicker in games than his 40 suggests |
| **Sinks his hips** | Lowers center of gravity to stop and cut sharply without losing balance |
| **Twitchy / explosive** | Quick, sudden movement |
| **Stiff / high-cut** | Moves upright; struggles to change direction |
| **Long speed vs. short-area quickness** | Top speed over distance vs. agility in a small space |
| **Bend** | An edge rusher's ability to lean and turn tightly around a blocker |
| **Transition** | A DB switching from backpedaling to running forward or sideways |
| **On film / the tape** | Game video scouts watch; the reference judges will mentally check our results against |

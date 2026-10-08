# Competition landscape

What other competitors are doing and what the hosts have clarified. Checked Oct 8, 2026 (two days after launch). Recheck every week or two: novelty is scored, so we need to know what's already public.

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

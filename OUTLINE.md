# Writeup outline (draft, Oct 16)

**Working title:** *What the Sensors Can't See: Scouts, Combine Tracking, and Rookie Speed*
(Alternatives: "Trust the Tracker or the Scout?" · "Two Ways to Watch a Prospect". Avoid "film" for scouting reports; a public notebook already uses "film vs. Combine" for game tracking.)

**Thesis (one sentence):** Combine tracking measures straight-line speed better than any stopwatch, but it's blind to agility. Scouts' written judgments catch a little game speed the sensors miss, and *neither* foresees which rookie receivers get open. Teams should know which number to trust for which trait.

**Audience and use:** scouting departments deciding how much weight a tracked Combine number deserves next to their scouts' notes, trait by trait.

---

| # | Section | ~Words | Figure / table | Status |
|---|---|---|---|---|
| 1 | **Hook: Puka Nacua.** Fastest gauntlet speed of his class; 12th percentile in-game top speed; 10th percentile separation; two Pro Bowls. Scouts called him "best in linear modes" with "near-elite body control in contested situations". The numbers that look like speed weren't why he won. | 150 | **Fig 1:** Combine rep vs. 70-yd TD animation | ✅ ready |
| 2 | **The question.** Agility tests are vanishing (over half our cohort has no 3-cone/shuttle), while every prospect now has 10 Hz tracking. What does tracking actually add, and what do scouts still see that it can't? | 150 | — | ✅ |
| 3 | **How we tested it.** Reliability before results; pre-registered hypotheses (dated commits); scouting reports turned into trait tags by two independent coders (agreement gate, one revision logged); replication on a fresh position group. | 300 | **Fig 2:** "what tracking can measure" reliability heatmap | ✅ (needs polish) |
| 4 | **Finding 1: speed is the sensors' home turf.** Tracked 40 top speed is near-perfectly repeatable (0.99) and carries into games (r = 0.57). Scouts' speed language agrees with it (r = 0.52). | 250 | **Fig 3:** 40 vs. game speed scatter (+ gauntlet panel) | ✅ |
| 5 | **Finding 2: scouts add a little.** Holding the 40 fixed, scouts' speed notes still predict game speed on deep plays: r = 0.26 in WRs, 0.26 in DBs; pooled 0.26 [0.04, 0.45]. Small, consistent, suggestive. Role (deep-route usage) explains part of the raw link and is controlled. | 300 | **Fig 4:** forest plot (WR, DB, pooled) | ⚠️ needs a stronger, actionable angle |
| 6 | **Finding 3: the blind spots.** (a) 10 Hz can't resolve short-area quickness: within a position, 10-yd splits differ by less than one frame; drill braking doesn't repeat. (b) Rookie separation is ~1.5% player-attributable per route, and no tracked *or* scouted trait predicts it. | 300 | **Fig 5:** "who sees what" matrix (sensors vs. scouts × trait) | ✅ results; figure to build |
| 7 | **Case studies.** Nacua (scouts right, sensors misleading); Jalin Hyatt (both agree: elite speed, "linear athlete"); one where scouts and sensors disagree and the game settled it. | 200 | **Fig 6:** mini player cards | 🔲 pick third case |
| 8 | **Using it: a trust guide.** Trait by trait: trust the tracker (top speed), lean on scouts (game speed beyond the 40, agility), trust neither (rookie separation; it's role and scheme). Plus how many reps a tracked number needs. | 200 | **Table 1:** trust guide | 🔲 draft |
| 9 | **Limits.** n ≈ 35–60 per test; PFN coverage thin for 2025; current (not draft) position from `players.nfl_position`; route-only WR snaps; correlational. | 150 | — | ✅ |
| | **Total** | **~2,000** | **6 figures + 1 table** (limit < 10) | |

Appendix (doesn't count toward limits): notebooks 01–06, `HYPOTHESES.md` log with every pass/fail, codebook, agreement tables.

---

**Rubric check:**

- **Football (30%):** the trust guide and case studies are usable by scouts. ⚠️ Weakest point: the positive finding is small.
- **Data science (30%):** pre-registration, reliability gates, two coders, fresh-sample replication, honest nulls. Strong.
- **Writeup (20%):** one clear question, one recurring case, plain language.
- **Data viz (20%):** animation hook, forest plot, "who sees what" matrix. Colorblind-safe palette throughout.

**Open items before Nov 4:**

1. **The anchor.** One positive, actionable finding, ideally from the football conversations: which traits do scouts trust, and are they right? Candidates: what kind of speed note scouts get right; scouts vs. sensors for pass-rush get-off (requires tagging DL reports).
2. Decide whether to tag DL/TE reports, which broadens "who sees what" beyond WR/DB.
3. Pick the third case study (a scouts-vs-sensors disagreement settled by game data).
4. Build Fig 4 and Fig 5; polish Fig 2.

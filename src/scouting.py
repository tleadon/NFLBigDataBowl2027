"""Scouting-report trait tags -> per-player scores (Amendment 3 definitions).

Tags live in data/external/ (git-ignored): one row per movement statement in a
pre-draft Pro Football Network report, with a trait code from CODEBOOK and a
polarity of +1 / 0 / -1. Full report text is never stored in the repo.
"""
from pathlib import Path

import numpy as np
import pandas as pd

EXTERNAL = Path(__file__).resolve().parents[1] / "data" / "external"

CODEBOOK = {
    "top_speed": 'long speed, deep speed, "burner", vertical threat because of speed, build-up speed, '
                 '"lacks speed", "average speed"',
    "burst": 'explosiveness, first step, acceleration, release quickness off the line, "slow off the line"',
    "cod_agility": 'suddenness, twitch, change of direction, hip fluidity, sinking hips, "stiff", "high-cut", '
                   '"tight-hipped", "linear athlete", gearing down or rounding routes due to movement limits',
    "route_sharpness": "crispness of breaks, separation at the break, route tempo and pacing, deceleration into "
                       "breaks (movement at the break, not route knowledge)",
    "body_control": "body control, balance, adjusting to the ball in the air, footwork near the sideline",
    "play_strength": "physicality, beating press or jams with strength, contested-catch strength, breaking tackles",
    "yac_elusiveness": "making defenders miss after the catch, elusiveness, open-field running",
}
NON_TAGS = {"NONE", "NOT_FOUND"}


def load_wr_tags() -> pd.DataFrame:
    """Pilot + remaining WR tags, with the writer parsed out of `source`."""
    pilot = pd.read_csv(EXTERNAL / "scout_tags_wr_pilot.csv")
    rest = pd.read_csv(EXTERNAL / "scout_tags_wr_rest.csv")
    tags = pd.concat([pilot, rest], ignore_index=True)
    tags["writer"] = tags["source"].str.extract(r"\(([^)]+)\)")[0]
    return tags


def trait_scores(tags: pd.DataFrame, key: str = "player") -> pd.DataFrame:
    """One row per player: mean polarity per trait (NaN if no tag), the scout
    agility score (mean of available cod_agility and route_sharpness scores),
    the writer and the number of movement tags."""
    t = tags[~tags["trait"].isin(NON_TAGS)]
    scores = t.pivot_table(index=key, columns="trait", values="polarity", aggfunc="mean")
    # WR codebook columns always present (NaN if unused); other positions' traits (e.g. DB `backpedal`) kept as found
    extra = sorted(set(scores.columns) - set(CODEBOOK))
    scores = scores.reindex(columns=list(CODEBOOK) + extra)
    scores["scout_agility"] = scores[["cod_agility", "route_sharpness"]].mean(axis=1, skipna=True)
    meta = tags.groupby(key).agg(writer=("writer", "first"),
                                 n_tags=("trait", lambda s: int((~s.isin(NON_TAGS)).sum())),
                                 found=("trait", lambda s: not (s == "NOT_FOUND").all()))
    return meta.join(scores).reset_index()


def agreement(a: pd.DataFrame, b: pd.DataFrame, traits=("top_speed", "cod_agility", "route_sharpness")) -> pd.DataFrame:
    """Agreement between two independent codings of the same reports, per trait:
    presence agreement (both tag the trait or both don't) and sign agreement of
    the per-player trait score among players both tagged."""
    sa, sb = trait_scores(a), trait_scores(b)
    m = sa.merge(sb, on="player", suffixes=("_a", "_b"))
    rows = []
    for tr in traits:
        x, y = m[f"{tr}_a"], m[f"{tr}_b"]
        both = x.notna() & y.notna()
        rows.append({"trait": tr, "players": len(m),
                     "presence_agree": float((x.notna() == y.notna()).mean()),
                     "both_tagged": int(both.sum()),
                     "sign_agree": float((np.sign(x[both]) == np.sign(y[both])).mean()) if both.any() else np.nan,
                     "score_r": float(x[both].corr(y[both])) if both.sum() > 2 else np.nan})
    return pd.DataFrame(rows)

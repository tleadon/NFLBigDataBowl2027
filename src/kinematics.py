"""Kinematics from 10 Hz tracking: smoothing, signed acceleration, heading, and
cut detection. Shared by combine-drill and in-game analyses so both sides are
measured identically.

Conventions: positions in yards, time in seconds, speeds in yd/s.
"""
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

DT = 0.1           # seconds per frame
WINDOW = 7         # Savitzky–Golay window (frames); see notebook 02 for sensitivity
POLY = 2
MIN_MOVING = 1.0   # yd/s; heading is unreliable below this


def smooth_track(x: np.ndarray, y: np.ndarray, window: int = WINDOW) -> dict:
    """Smoothed velocity, speed, signed tangential acceleration, heading and
    turn rate for one continuous trajectory.

    The provided `a` column is an unsigned magnitude, so braking must come
    from here: tangential acceleration is the component of the acceleration
    vector along the direction of travel (negative = braking).
    """
    n = len(x)
    w = min(window, n if n % 2 else n - 1)
    if w < POLY + 2:
        raise ValueError("trajectory too short to smooth")
    vx = savgol_filter(x, w, POLY, deriv=1, delta=DT)
    vy = savgol_filter(y, w, POLY, deriv=1, delta=DT)
    ax = savgol_filter(x, w, POLY, deriv=2, delta=DT)
    ay = savgol_filter(y, w, POLY, deriv=2, delta=DT)
    speed = np.hypot(vx, vy)
    with np.errstate(invalid="ignore", divide="ignore"):
        a_tan = np.where(speed > 1e-6, (vx * ax + vy * ay) / speed, 0.0)
    heading = np.degrees(np.unwrap(np.arctan2(vy, vx)))
    turn_rate = np.gradient(heading, DT)            # deg/s
    turn_rate[speed < MIN_MOVING] = np.nan
    return {"vx": vx, "vy": vy, "speed": speed, "a_tan": a_tan,
            "heading": heading, "turn_rate": turn_rate}


def sharp_cut(speed: np.ndarray, a_tan: np.ndarray, heading: np.ndarray,
              min_entry: float = 4.0, search_s: float = 2.5, min_turn: float = 60.0) -> dict | None:
    """Metrics for the primary plant-and-turn cut (curl, comeback style).

    Entry = first speed peak reaching 75% of the attempt's max speed.
    Cut = speed minimum within `search_s` seconds after entry.
    Returns None if no qualifying cut (entry too slow or turn too small).
    """
    vmax = np.nanmax(speed)
    if vmax < min_entry:
        return None
    above = np.where(speed >= 0.75 * vmax)[0]
    i = above[0]
    while i + 1 < len(speed) and speed[i + 1] >= speed[i]:   # climb to the local peak
        i += 1
    i_entry = i
    hi = min(len(speed), i_entry + int(search_s / DT) + 1)
    if hi - i_entry < 3:
        return None
    i_cut = i_entry + int(np.argmin(speed[i_entry:hi]))
    j = min(len(speed) - 1, i_cut + int(1.0 / DT))         # 1 s after the cut
    turn = abs(heading[j] - heading[i_entry])
    if turn < min_turn:
        return None
    entry = speed[i_entry]
    below = np.where(speed[i_entry:i_cut + 1] < 0.8 * entry)[0]
    i_brake_start = i_entry + (below[0] if len(below) else 0)
    return {
        "entry_speed": entry,
        "min_speed": speed[i_cut],
        "retention": speed[i_cut] / entry,
        "peak_brake": -np.min(a_tan[i_entry:i_cut + 1]),          # yd/s², positive = harder braking
        "brake_time": (i_cut - i_brake_start) * DT,               # s from 80% of entry to the bottom
        "peak_reaccel": np.max(a_tan[i_cut:j + 1]),               # yd/s² in the 1 s after the cut
        "exit_speed_1s": speed[j],
        "turn_deg": turn,
        "i_entry": i_entry, "i_cut": i_cut,
    }


def primary_cut(speed: np.ndarray, a_tan: np.ndarray, heading: np.ndarray,
                half_window_s: float = 0.5, min_speed: float = 4.0, min_turn: float = 30.0) -> dict | None:
    """Metrics for the sharpest direction change in a trajectory (any route shape).

    Cut frame = where heading changes most over ±`half_window_s`, considering
    only frames after the player first reaches `min_speed`. Entry speed is the
    max speed in the 1.5 s before the cut window; braking and the speed
    minimum are measured from entry through the end of the cut window.
    """
    n = len(speed)
    h = int(round(half_window_s / DT))
    started = np.where(speed >= min_speed)[0]
    if len(started) == 0 or n < 2 * h + 3:
        return None
    lo = max(started[0], h)
    if lo >= n - h:
        return None
    idx = np.arange(lo, n - h)
    turn = np.abs(heading[idx + h] - heading[idx - h])
    moving = (speed[idx - h] >= MIN_MOVING) & (speed[idx + h] >= MIN_MOVING)
    turn = np.where(moving, turn, -1)
    k = int(np.argmax(turn))
    if turn[k] < min_turn:
        return None
    i_cut = idx[k]
    a, b = i_cut - h, i_cut + h
    e0 = max(0, a - int(1.5 / DT))
    i_entry = e0 + int(np.argmax(speed[e0:a + 1]))
    i_min = i_entry + int(np.argmin(speed[i_entry:b + 1]))
    entry = speed[i_entry]
    j = min(n - 1, i_min + int(1.0 / DT))
    return {
        "entry_speed": entry,
        "min_speed": speed[i_min],
        "retention": speed[i_min] / entry if entry > 0 else np.nan,
        "peak_brake": -np.min(a_tan[i_entry:i_min + 1]) if i_min > i_entry else 0.0,
        "peak_reaccel": np.max(a_tan[i_min:j + 1]),
        "turn_deg": float(turn[k]),
        "i_cut": i_cut,
    }


def _cross_time(values: np.ndarray, target: float, start: int = 0) -> float:
    """Sub-frame time (s) when a non-decreasing series first reaches `target`,
    by linear interpolation between frames. NaN if never reached."""
    idx = np.where(values[start:] >= target)[0]
    if len(idx) == 0:
        return np.nan
    i = start + idx[0]
    if i == 0:
        return 0.0
    v0, v1 = values[i - 1], values[i]
    frac = (target - v0) / (v1 - v0) if v1 > v0 else 0.0
    return (i - 1 + frac) * DT


def timing_measures(speed: np.ndarray, heading: np.ndarray, onset_speed: float = 0.5,
                    half_window_s: float = 0.5, min_speed: float = 3.0) -> dict:
    """Distance-based timing measures for one rep. These integrate over many
    frames, so they should be less noisy than single-frame peaks.

    - t_5yd / t_10yd: seconds from movement onset to 5 / 10 yards of path.
    - cut_split_5 / cut_split_10: seconds to cover the 5 / 10 yards of path
      centred on the sharpest turn (like a stopwatch split through the break).
    - turn_time: seconds to complete the middle 80% (10%→90%) of the heading
      change across the sharpest turn's ±1 s neighbourhood.
    """
    out = {k: np.nan for k in ("t_5yd", "t_10yd", "cut_split_5", "cut_split_10", "turn_time", "cut_turn_deg")}
    path = np.concatenate([[0.0], np.cumsum((speed[1:] + speed[:-1]) / 2 * DT)])
    moving = np.where(speed > onset_speed)[0]
    if len(moving) == 0:
        return out
    on = moving[0]
    t_on = _cross_time(speed, onset_speed) if on > 0 else 0.0
    for d in (5, 10):
        t = _cross_time(path, path[on] + d, on)
        out[f"t_{d}yd"] = t - t_on if np.isfinite(t) else np.nan

    n, h = len(speed), int(round(half_window_s / DT))
    started = np.where(speed >= min_speed)[0]
    if len(started) == 0 or n < 2 * h + 3:
        return out
    lo = max(started[0], h)
    if lo >= n - h:
        return out
    idx = np.arange(lo, n - h)
    turn = np.abs(heading[idx + h] - heading[idx - h])
    ok = (speed[idx - h] >= MIN_MOVING) & (speed[idx + h] >= MIN_MOVING)
    turn = np.where(ok, turn, -1)
    k = int(np.argmax(turn))
    if turn[k] < 30:
        return out
    i_cut = idx[k]
    out["cut_turn_deg"] = float(turn[k])
    for d in (5, 10):
        a = path[i_cut] - d / 2
        b = path[i_cut] + d / 2
        if a >= 0 and b <= path[-1]:
            out[f"cut_split_{d}"] = _cross_time(path, b) - _cross_time(path, a)
    w = int(1.0 / DT)
    a, b = max(0, i_cut - w), min(n - 1, i_cut + w)
    seg = heading[a:b + 1] - heading[a]
    sign = np.sign(seg[-1]) or 1.0
    seg = seg * sign                       # make the turn increase
    total = seg[-1]
    if total > 15:
        prog = np.maximum.accumulate(seg)  # monotone progress through the turn
        out["turn_time"] = _cross_time(prog, 0.9 * total) - _cross_time(prog, 0.1 * total)
    return out


def fit_sprint(speed: np.ndarray) -> dict | None:
    """Fit the mono-exponential sprint model v(t) = vmax·(1 − exp(−(t − t0)/τ))
    to the acceleration phase of a straight sprint (frames up to peak speed).

    t0 (the true start) is a free parameter, which removes the ambiguity of
    recordings that begin with the player already moving. Returns vmax (yd/s),
    tau (s), a0 = vmax/τ (initial acceleration, yd/s²), the model's 10-yard
    split, and fit RMSE; None if the fit fails.
    """
    from scipy.optimize import curve_fit

    i_peak = int(np.argmax(speed))
    if i_peak < 8:
        return None
    t = np.arange(i_peak + 1) * DT
    v = speed[: i_peak + 1]

    def model(t, vmax, tau, t0):
        return np.where(t > t0, vmax * (1 - np.exp(-(t - t0) / tau)), 0.0)

    try:
        (vmax, tau, t0), _ = curve_fit(model, t, v, p0=(v.max(), 1.0, -0.2),
                                       bounds=([4, 0.2, -2.0], [14, 3.0, 1.0]), maxfev=5000)
    except (RuntimeError, ValueError):
        return None
    rmse = float(np.sqrt(np.mean((model(t, vmax, tau, t0) - v) ** 2)))
    # distance from model start: d(t) = vmax·(t − τ·(1 − e^(−t/τ))); solve d = 10
    tt = np.linspace(0, 5, 5001)
    d = vmax * (tt - tau * (1 - np.exp(-tt / tau)))
    t10 = float(np.interp(10, d, tt))
    return {"vmax": vmax, "tau": tau, "a0": vmax / tau, "t0": t0, "split10_model": t10, "fit_rmse": rmse}


def fit_burst(speed: np.ndarray, frac: float = 0.9) -> dict | None:
    """Burst from a straight sprint (Amendment 2 definition): fit
    v(t) = vmax·(1 − e^(−(t − t0)/τ)) with vmax FIXED to the rep's measured
    top speed, using frames up to `frac` of that top speed. Fixing vmax
    removes the vmax/τ trade-off that makes the free fit unstable.
    Returns tau (s; smaller = more explosive), the model's 10-yard split,
    vmax and t0; None if the fit fails.
    """
    from scipy.optimize import curve_fit

    vmax = float(np.max(speed))
    i_peak = int(np.argmax(speed))
    v = speed[: i_peak + 1]
    k = int(np.argmax(v >= frac * vmax))
    if k < 5:
        return None
    t = np.arange(k + 1) * DT

    def model(t, tau, t0):
        return np.where(t > t0, vmax * (1 - np.exp(-(t - t0) / tau)), 0.0)

    try:
        (tau, t0), _ = curve_fit(model, t, v[: k + 1], p0=(1.0, -0.2), bounds=([0.2, -2.0], [3.0, 1.0]))
    except (RuntimeError, ValueError):
        return None
    tt = np.linspace(0, 5, 5001)
    d = vmax * (tt - tau * (1 - np.exp(-tt / tau)))
    return {"tau": tau, "split10_model": float(np.interp(10, d, tt)), "vmax": vmax, "t0": t0}


def attempt_tracks(df: pd.DataFrame, id_col: str = "event_id") -> pd.DataFrame:
    """Add smoothed kinematics to a frame-level dataframe sorted by id and time."""
    out = []
    for _, g in df.groupby(id_col, sort=False):
        if len(g) < POLY + 2:
            continue
        k = smooth_track(g["x"].to_numpy(), g["y"].to_numpy())
        out.append(g.assign(**{c: k[c] for c in ("speed", "a_tan", "heading", "turn_rate")}))
    return pd.concat(out, ignore_index=True)

"""Driving phase classification and energy analysis."""

import numpy as np

from .numerics import validate_time_series


def classify_driving_phase(
    speed_kmh,
    power_W,
    stationary_speed_kmh=2,
    coast_power_W=20,
    propulsion_power_W=100
):

    speed = np.asarray(speed_kmh, dtype=float)
    power = np.asarray(power_W, dtype=float)

    if speed.shape != power.shape:
        raise ValueError(
            "Speed and power shapes must match."
        )

    if (
        not np.isfinite([
            stationary_speed_kmh,
            coast_power_W,
            propulsion_power_W
        ]).all()
        or stationary_speed_kmh < 0
        or not 0 < coast_power_W < propulsion_power_W
    ):
        raise ValueError(
            "Invalid driving thresholds."
        )

    valid = (
        np.isfinite(speed)
        & np.isfinite(power)
        & (speed >= 0)
    )

    conditions = [
        ~valid,
        speed <= stationary_speed_kmh,
        power < -coast_power_W,
        np.abs(power) <= coast_power_W,
        power >= propulsion_power_W
    ]

    choices = [
        "unknown",
        "stationary_or_slow",
        "negative_power",
        "coast_candidate",
        "propulsion_candidate"
    ]

    return np.select(
        conditions,
        choices,
        default="transition"
    )

def build_phase_intervals(
    times,
    speed_ms,
    power_W,
    start_s,
    end_s,
    coast_power_W=20,
    propulsion_power_W=100,
    stationary_speed_kmh=2
):

    t, v, p = validate_time_series(
        times,
        speed_ms,
        power_W
    )

    if not t[0] <= start_s < end_s <= t[-1]:
        raise ValueError(
            "Invalid interval boundaries."
        )

    left = np.maximum(
        t[:-1],
        start_s
    )

    right = np.minimum(
        t[1:],
        end_s
    )

    valid = right > left

    left = left[valid]
    right = right[valid]

    duration = right - left

    mean_power = (
        np.interp(left, t, p)
        + np.interp(right, t, p)
    ) / 2

    speed_kmh = v[:-1][valid] * 3.6

    phase = classify_driving_phase(
        speed_kmh,
        mean_power,
        stationary_speed_kmh=stationary_speed_kmh,
        coast_power_W=coast_power_W,
        propulsion_power_W=propulsion_power_W
    )

    return {
        "start_s": left,
        "end_s": right,
        "duration_s": duration,
        "speed_kmh": speed_kmh,
        "mean_power_W": mean_power,
        "energy_Wh": mean_power * duration / 3600,
        "phase": phase
    }

def summarize_phases(intervals):

    duration = intervals["duration_s"]
    energy = intervals["energy_Wh"]
    phases = intervals["phase"]

    total = float(duration.sum())

    records = []

    for phase in np.unique(phases):

        mask = phases == phase

        dt = float(duration[mask].sum())
        e = float(energy[mask].sum())

        records.append({

            "phase": str(phase),

            "duration_s": dt,

            "energy_Wh": e,

            "mean_power_W": e * 3600 / dt,

            "duration_pct": 100 * dt / total
        })

    return records


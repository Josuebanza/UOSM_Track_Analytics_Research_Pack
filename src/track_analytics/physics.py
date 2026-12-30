"""Vehicle dynamics and kinetic energy analytics."""

import numpy as np

from .numerics import (
    validate_time_series,
    integrate_between
)


def estimate_acceleration(
    times,
    speed_ms,
    half_window_s=1.0
):

    t, v = validate_time_series(
        times,
        speed_ms
    )

    h = float(half_window_s)

    if not np.isfinite(h) or h <= 0:
        raise ValueError(
            "Half-window must be positive."
        )

    acceleration = (

        np.interp(t + h, t, v)

        - np.interp(t - h, t, v)

    ) / (2 * h)

    acceleration[
        (t - h < t[0])
        | (t + h > t[-1])
    ] = np.nan

    return acceleration

def specific_kinetic_energy(speed_ms):

    v = np.asarray(speed_ms, dtype=float)

    if (
        not np.isfinite(v).all()
        or np.any(v < 0)
    ):
        raise ValueError(
            "Expected finite non-negative speed."
        )

    return 0.5 * v ** 2


def kinetic_energy_J(mass_kg, speed_ms):

    if (
        not np.isfinite(mass_kg)
        or mass_kg <= 0
    ):
        raise ValueError(
            "Mass must be positive."
        )

    return (
        mass_kg
        * specific_kinetic_energy(speed_ms)
    )

def analyze_vehicle_interval(
    start_s,
    end_s,
    times,
    speed_ms,
    power_W
):

    t, v, p = validate_time_series(
        times,
        speed_ms,
        power_W
    )

    if (
        not t[0] <= start_s < end_s <= t[-1]
        or np.any(v < 0)
    ):
        raise ValueError(
            "Invalid boundaries or speed."
        )

    dt = float(end_s - start_s)

    v0, v1 = map(
        float,
        np.interp(
            [start_s, end_s],
            t,
            v
        )
    )

    energy_J = float(
        integrate_between(
            t, p,
            start_s, end_s
        )
    )

    distance = float(
        integrate_between(
            t, v,
            start_s, end_s
        )
    )

    k0, k1 = map(
        float,
        specific_kinetic_energy([v0, v1])
    )

    return {
        "duration_s": dt,
        "distance_m": distance,

        "entry_speed_kmh": v0 * 3.6,
        "exit_speed_kmh": v1 * 3.6,

        "mean_acceleration_ms2": (
            (v1 - v0) / dt
        ),

        "electrical_energy_Wh": energy_J / 3600,

        "mean_power_W": energy_J / dt,

        "entry_kinetic_J_per_kg": k0,

        "exit_kinetic_J_per_kg": k1,

        "delta_kinetic_J_per_kg": k1 - k0
    }
    

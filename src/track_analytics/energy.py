"""Electrical energy and performance analytics."""

from dataclasses import dataclass

import numpy as np

from .numerics import integrate_between


@dataclass(frozen=True)
class IntervalPerformance:
    duration_s: float
    distance_km: float
    energy_Wh: float
    mean_speed_kmh: float
    mean_power_W: float
    consumption_Wh_per_km: float | None
    efficiency_km_per_kWh: float | None


def analyze_interval(
    times,
    speed_ms,
    power_W,
    start_s,
    end_s,
) -> IntervalPerformance:
    """Summarize distance and electrical energy over a time interval."""
    speed_ms = np.asarray(speed_ms, dtype=float)

    if np.any(speed_ms < 0):
        raise ValueError("Speed must be non-negative.")

    duration_s = float(end_s - start_s)

    distance_m = float(
        integrate_between(times, speed_ms, start_s, end_s)
    )
    energy_J = float(
        integrate_between(times, power_W, start_s, end_s)
    )

    distance_km = distance_m / 1000
    energy_Wh = energy_J / 3600

    return IntervalPerformance(
        duration_s=duration_s,
        distance_km=distance_km,
        energy_Wh=energy_Wh,
        mean_speed_kmh=distance_m / duration_s * 3.6,
        mean_power_W=energy_J / duration_s,
        consumption_Wh_per_km=(
            energy_Wh / distance_km if distance_km > 0 else None
        ),
        efficiency_km_per_kWh=(
            distance_km / (energy_Wh / 1000) if energy_Wh > 0 else None
        ),
    )



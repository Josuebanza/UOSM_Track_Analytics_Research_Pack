"""Reusable numerical computing utilities."""

import numpy as np


def integrate_between(times, values, start_s, end_s):
    """Integrate sampled values between two time boundaries.

    Boundary values are linearly interpolated.
    Integration uses the trapezoidal rule.
    """

    times = np.asarray(times, dtype=float)
    values = np.asarray(values, dtype=float)

    assert times.ndim == 1
    assert times.shape == values.shape
    assert np.isfinite(times).all()
    assert np.isfinite(values).all()
    assert np.all(np.diff(times) > 0)

    assert times[0] <= start_s < end_s <= times[-1]

    mask = (
        (times > start_s)
        & (times < end_s)
    )

    start_value = np.interp(
        start_s, times, values
    )

    end_value = np.interp(
        end_s, times, values
    )

    interval_times = np.concatenate([
        [start_s],
        times[mask],
        [end_s]
    ])

    interval_values = np.concatenate([
        [start_value],
        values[mask],
        [end_value]
    ])

    return np.trapezoid(
        interval_values,
        x=interval_times
    )
    
def validate_time_series(times, *signals):

    t = np.asarray(times, dtype=float)

    arrays = tuple(
        np.asarray(s, dtype=float)
        for s in signals
    )

    if (
        t.ndim != 1
        or len(t) < 2
        or not np.isfinite(t).all()
        or np.any(np.diff(t) <= 0)
        or any(
            s.shape != t.shape
            or not np.isfinite(s).all()
            for s in arrays
        )
    ):
        raise ValueError(
            "Expected finite aligned 1D signals "
            "and increasing times."
        )

    return (t, *arrays)
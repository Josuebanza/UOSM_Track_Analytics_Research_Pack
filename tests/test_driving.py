import numpy as np
import pytest

from track_analytics.driving import (
    classify_driving_phase,
    build_phase_intervals,
    summarize_phases
)


def test_classification():

    result = classify_driving_phase(
        [0, 30, 30, 30, 30, 0, np.nan],
        [5, 5, 500, 60, -100, 500, 5]
    )

    assert result.tolist() == [
        "stationary_or_slow",
        "coast_candidate",
        "propulsion_candidate",
        "transition",
        "negative_power",
        "stationary_or_slow",
        "unknown"
    ]


def test_threshold_boundaries():

    result = classify_driving_phase(
        [30] * 4,
        [-20, 20, 100, 99]
    )

    assert result.tolist() == [
        "coast_candidate",
        "coast_candidate",
        "propulsion_candidate",
        "transition"
    ]


def test_invalid_thresholds():

    with pytest.raises(ValueError):

        classify_driving_phase(
            [30],
            [5],
            coast_power_W=100
        )


def test_clipped_intervals():

    rows = build_phase_intervals(
        [0, 1, 2],
        [10, 10, 10],
        [100, 200, 300],
        0.5,
        1.5
    )

    np.testing.assert_allclose(
        rows["duration_s"],
        [0.5, 0.5]
    )

    assert rows["energy_Wh"].sum() == pytest.approx(
        200 / 3600
    )


def test_summary():

    rows = build_phase_intervals(
        [0, 1, 2, 3],
        [10, 10, 10, 10],
        [5, 5, 500, 500],
        0,
        3
    )

    summary = {
        r["phase"]: r
        for r in summarize_phases(rows)
    }

    assert summary["coast_candidate"][
        "duration_s"
    ] == pytest.approx(1)

    assert summary["propulsion_candidate"][
        "duration_s"
    ] == pytest.approx(2)

    assert sum(
        r["duration_pct"]
        for r in summary.values()
    ) == pytest.approx(100)

    assert sum(
        r["energy_Wh"]
        for r in summary.values()
    ) == pytest.approx(
        rows["energy_Wh"].sum()
    )


def test_invalid_time():

    with pytest.raises(ValueError):

        build_phase_intervals(
            [0, 0],
            [10, 10],
            [5, 5],
            0,
            1
        )


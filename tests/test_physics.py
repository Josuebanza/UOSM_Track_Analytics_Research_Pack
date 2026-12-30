import numpy as np
import pytest

from track_analytics.physics import (
    estimate_acceleration,
    specific_kinetic_energy,
    kinetic_energy_J,
    analyze_vehicle_interval
)


def test_acceleration():

    a = estimate_acceleration(
        [0, 1, 2, 3, 4],
        [0, 2, 4, 6, 8]
    )

    np.testing.assert_allclose(
        a,
        [np.nan, 2, 2, 2, np.nan],
        equal_nan=True
    )


def test_irregular_acceleration():

    t = np.array([
        0, 0.3, 1.5, 2.2, 4
    ])

    a = estimate_acceleration(
        t,
        3 * t
    )

    np.testing.assert_allclose(
        a[2:4],
        [3, 3]
    )


def test_invalid_window():

    with pytest.raises(ValueError):

        estimate_acceleration(
            [0, 1],
            [0, 1],
            0
        )


def test_kinetic_energy():

    assert kinetic_energy_J(
        100, 10
    ) == pytest.approx(5000)

    np.testing.assert_allclose(
        specific_kinetic_energy(
            [0, 10, 20]
        ),
        [0, 50, 200]
    )


def test_invalid_mass():

    with pytest.raises(ValueError):

        kinetic_energy_J(0, 10)


def test_vehicle_interval():

    r = analyze_vehicle_interval(
        0,
        10,
        [0, 5, 10],
        [0, 5, 10],
        [500, 500, 500]
    )

    assert r["distance_m"] == pytest.approx(50)

    assert r["mean_acceleration_ms2"] == pytest.approx(1)

    assert r["delta_kinetic_J_per_kg"] == pytest.approx(50)

    assert r["electrical_energy_Wh"] == pytest.approx(
        5000 / 3600
    )


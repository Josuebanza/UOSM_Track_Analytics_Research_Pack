import pytest

from track_analytics.energy import (
    analyze_interval
)

def test_constant_signals():

    m = analyze_interval(
        times=[0, 10],
        speed_ms=[10, 10],
        power_W=[360, 360],
        start_s=0,
        end_s=10
    )

    assert m.distance_km == pytest.approx(0.1)

    assert m.energy_Wh == pytest.approx(1)

    assert m.mean_speed_kmh == pytest.approx(36)

    assert (
        m.consumption_Wh_per_km
        == pytest.approx(10)
    )

    assert (
        m.efficiency_km_per_kWh
        == pytest.approx(100)
    )

def test_zero_distance():

    m = analyze_interval(
        [0, 10],
        [0, 0],
        [360, 360],
        0, 10
    )

    assert m.consumption_Wh_per_km is None


def test_zero_energy():

    m = analyze_interval(
        [0, 10],
        [10, 10],
        [0, 0],
        0, 10
    )

    assert m.efficiency_km_per_kWh is None

def test_additivity():

    t = [0, 1, 3]

    v = [5, 10, 9]

    p = [100, 200, 400]

    whole = analyze_interval(
        t, v, p, 0, 3
    )

    a = analyze_interval(
        t, v, p, 0, 1.5
    )

    b = analyze_interval(
        t, v, p, 1.5, 3
    )

    assert whole.energy_Wh == pytest.approx(
        a.energy_Wh + b.energy_Wh
    )

    assert whole.distance_km == pytest.approx(
        a.distance_km + b.distance_km
    )
    

import numpy as np
import pytest

from track_analytics.geometry import (
    gps_to_xy,
    segment_intersection,
    interpolate_time
)

def test_projection_origin():

    x, y = gps_to_xy(45, -75, 45, -75)

    assert (x, y) == pytest.approx((0, 0))

def test_projection_north():

    x, y = gps_to_xy(
        45.001, -75,
        45, -75
    )

    assert x == pytest.approx(0)
    assert y == pytest.approx(111.195, abs=0.001)

def test_crossing():

    result = segment_intersection(
        [0, -2],
        [0, 2],
        [-5, 0],
        [5, 0]
    )

    assert result is not None

    np.testing.assert_allclose(
        result["point"],
        [0, 0],
        atol=1e-9
    )

    assert result["t"] == pytest.approx(0.5)

def test_endpoint():

    result = segment_intersection(
        [0, -2],
        [0, 0],
        [-5, 0],
        [5, 0]
    )

    assert result is not None

    assert result["t"] == pytest.approx(1)

@pytest.mark.parametrize(
    "a,b",
    [
        ([0, 1], [4, 1]),
        ([8, -2], [8, 2])
    ]
)
def test_no_intersection(a, b):

    assert segment_intersection(
        a, b,
        [-5, 0],
        [5, 0]
    ) is None

def test_interpolate_time():

    result = interpolate_time(
        12, 13, 0.4
    )

    assert result == pytest.approx(12.4)
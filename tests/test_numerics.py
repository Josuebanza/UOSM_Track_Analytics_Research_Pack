import pytest

from track_analytics.numerics import integrate_between

def test_partial_interval():

    result = integrate_between(
        [0, 1, 2],
        [100, 200, 300],
        0.5,
        1.5
    )

    assert result == pytest.approx(200)
    
def test_additivity():

    t = [0, 1, 2]
    p = [100, 200, 300]

    total = integrate_between(
        t, p, 0, 2
    )

    first = integrate_between(
        t, p, 0, 0.7
    )

    second = integrate_between(
        t, p, 0.7, 2
    )

    assert total == pytest.approx(
        first + second
    )
    
def test_irregular_sampling():

    result = integrate_between(
        [0, 0.2, 2],
        [500, 500, 500],
        0,
        2
    )

    assert result == pytest.approx(1000)
    

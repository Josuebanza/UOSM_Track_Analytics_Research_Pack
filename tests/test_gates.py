import numpy as np
import pytest

from track_analytics.gates import (
    GateDetector,
    detect_forward_crossings
)


GATE_C = [-5, 0]
GATE_D = [5, 0]
DIRECTION = [0, 1]


@pytest.mark.parametrize(
    "y_values,x,times,expected_count",
    [
        ([-4, 0, 6], 0, [0, 1, 2], 1),

        ([-4, 0, -4], 0, [0, 1, 2], 0),

        (
            [-4, 0.2, -0.2, 0.3, 4],
            0,
            [0, 1, 2, 3, 4],
            1
        ),

        ([4, 0, -4], 0, [0, 1, 2], 0),

        ([-4, 6], 8, [0, 1], 0),

        ([-4, 6], 0, [0, 5], 0)
    ]
)
def test_historical_scenarios(
    y_values,
    x,
    times,
    expected_count
):

    points = np.column_stack([
        np.full(len(y_values), x),
        y_values
    ])

    events = detect_forward_crossings(
        points,
        times,
        GATE_C,
        GATE_D,
        DIRECTION
    )

    assert len(events) == expected_count
    
def test_delayed_confirmation():

    detector = GateDetector(
        GATE_C, GATE_D, DIRECTION
    )

    assert detector.update([0, -4], 0) is None

    assert detector.update([0, 0], 1) is None

    event = detector.update([0, 6], 2)

    assert event is not None
    assert event.point_index == 1

    assert event.crossing_time_s == pytest.approx(1)
    assert event.confirmed_at_s == pytest.approx(2)


def test_multiple_crossings():

    events = detect_forward_crossings(
        [[0, -4], [0, 4], [0, -4], [0, 4]],
        [0, 1, 2, 3],
        GATE_C,
        GATE_D,
        DIRECTION
    )

    assert len(events) == 2


def test_gap_inside_uncertainty_band():

    events = detect_forward_crossings(
        [[0, -4], [0, 0], [0, 4]],
        [0, 1, 5],
        GATE_C,
        GATE_D,
        DIRECTION
    )

    assert len(events) == 0


def test_invalid_timestamp():

    detector = GateDetector(
        GATE_C, GATE_D, DIRECTION
    )

    detector.update([0, -4], 0)

    with pytest.raises(ValueError):

        detector.update([0, 4], 0)


def test_reset():

    detector = GateDetector(
        GATE_C, GATE_D, DIRECTION
    )

    detector.update([0, -4], 0)

    detector.reset()

    assert detector.update([0, 4], 0) is None
    

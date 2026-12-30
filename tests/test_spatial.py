import numpy as np
import pytest

from track_analytics.spatial import (
    extract_path,
    build_reference,
    project_point_to_reference,
    match_path,
    progress_to_time,
    build_spatial_bins,
    analyze_spatial_bins
)

def test_extract_path():

    t, p = extract_path(
        [0, 1, 2],
        [[0, 0], [10, 0], [20, 0]],
        0.5,
        1.5
    )

    np.testing.assert_allclose(
        t, [0.5, 1, 1.5]
    )

    np.testing.assert_allclose(
        p,
        [[5, 0], [10, 0], [15, 0]]
    )


def test_reference_duplicates():

    reference = build_reference([
        [0, 0],
        [0, 0],
        [10, 0],
        [10, 10]
    ])

    assert reference["total_length_m"] == pytest.approx(20)

    assert len(reference["lengths"]) == 2


def test_degenerate_reference():

    with pytest.raises(ValueError):

        build_reference([
            [0, 0],
            [0, 0]
        ])

@pytest.mark.parametrize(
    "point,s,error",
    [
        ([8, 3], 13, 2),
        ([12, 12], 20, np.sqrt(8)),
        ([-2, 0], 0, 2)
    ]
)
def test_projection(point, s, error):

    reference = build_reference([
        [0, 0],
        [10, 0],
        [10, 10]
    ])

    result = project_point_to_reference(
        point,
        reference
    )

    assert result["s_m"] == pytest.approx(s)

    assert (
        result["distance_to_reference_m"]
        == pytest.approx(error)
    )

def test_matching_backtracking():

    reference = build_reference([
        [0, 0],
        [100, 0]
    ])

    matched = match_path(
        [0, 1, 2, 3],
        [[0, 0], [60, 0], [55, 0], [100, 0]],
        reference
    )

    np.testing.assert_allclose(
        matched["s_m"],
        [0, 60, 60, 100]
    )

    np.testing.assert_allclose(
        matched["backtracking_m"],
        [0, 0, 5, 0]
    )


def test_plateau():

    result = progress_to_time(
        [0, 50, 75, 100],
        [0, 50, 50, 100],
        [0, 5, 10, 15]
    )

    np.testing.assert_allclose(
        result,
        [0, 5, 12.5, 15]
    )


def test_invalid_progress():

    with pytest.raises(ValueError):

        progress_to_time(
            [20],
            [0, 60, 50, 100],
            [0, 1, 2, 3]
        )

@pytest.mark.parametrize(
    "length,expected",
    [
        (120, [0, 50, 100, 120]),
        (100, [0, 50, 100])
    ]
)
def test_bins(length, expected):

    matched = {

        "s_m": np.array([0, length]),

        "elapsed_s": np.array([0, 10])
    }

    edges, times = build_spatial_bins(
        matched
    )

    np.testing.assert_allclose(
        edges,
        expected
    )

    assert np.all(np.diff(times) > 0)

def test_energy_conservation():

    matched = {

        "s_m": np.array([0, 50, 50, 100]),

        "elapsed_s": np.array([0, 5, 10, 15])
    }

    rows = analyze_spatial_bins(
        matched,
        telemetry_times=[0, 5, 10, 15],
        power_W=[360, 360, 360, 360]
    )

    assert sum(
        r["duration_s"] for r in rows
    ) == pytest.approx(15)

    assert sum(
        r["energy_Wh"] for r in rows
    ) == pytest.approx(1.5)

    assert rows[0]["energy_Wh"] == pytest.approx(0.5)

    assert rows[1]["energy_Wh"] == pytest.approx(1)
    

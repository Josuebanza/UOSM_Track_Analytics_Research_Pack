"""Optional integration test against the saved research notebook exports."""
import csv
from pathlib import Path
from numbers import Real
import numpy as np
import pytest

from track_analytics.adapters import load_normalized_csv
from track_analytics.track import Track
from track_analytics.pipeline import AnalysisConfig, analyze_session

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"

TABLES = [
    ("gate_events", "SEM_2023_all_gate_events.csv", ("crossing_time_s", "gate_id")),
    ("lap_performance", "SEM_2023_lap_performance.csv", ("lap_id",)),
    ("sectors", "SEM_2023_sector_intervals.csv", ("lap_id", "sector_id")),
    ("sector_performance", "SEM_2023_sector_performance.csv", ("lap_id", "sector_id")),
    ("matching_quality", "SEM_2023_matching_quality.csv", ("lap_id", "sector_id")),
    ("spatial_performance", "SEM_2023_spatial_performance.csv", ("lap_id", "sector_id", "bin_id")),
    ("driving_phases", "SEM_2023_driving_phase_summary.csv", ("lap_id", "sector_id", "phase")),
]


def _sort_key(row, keys):
    return tuple(str(row[k]) if k in ("gate_id", "phase") else float(row[k]) for k in keys)


def compare_csv(actual, path, keys):
    with path.open(encoding="utf-8-sig", newline="") as file:
        expected = list(csv.DictReader(file))
    assert len(actual) == len(expected), path.name
    for a, e in zip(sorted(actual, key=lambda r: _sort_key(r, keys)),
                    sorted(expected, key=lambda r: _sort_key(r, keys))):
        assert set(e) <= set(a), (path.name, set(e) - set(a))
        for k, value in e.items():
            observed = a[k]
            if isinstance(observed, (bool, np.bool_)):
                assert value.lower() in ("true", "false"), (path.name, k, value)
                assert bool(observed) == (value.lower() == "true"), (path.name, k)
            elif isinstance(observed, Real):
                assert float(observed) == pytest.approx(float(value), rel=0, abs=1e-6), (path.name, k, a, e)
            elif observed is None:
                assert value == "", (path.name, k)
            else:
                assert str(observed) == value, (path.name, k)


def test_historical_pipeline():
    files = ["SEM_2023_normalized.csv", "SEM_2023_track_model.json"] + [x[1] for x in TABLES]
    missing = [name for name in files if not (DATA / name).is_file()]
    if missing:
        pytest.skip("Missing historical fixtures: " + ", ".join(missing))
    session = load_normalized_csv(DATA / files[0])
    circuit = Track.load(DATA / files[1])
    result = analyze_session(session, circuit, AnalysisConfig(3500, 4200, 300, 900))
    assert len(result.gate_events) == 9
    assert len(result.laps) == 2 and all(row["lap_valid"] for row in result.laps)
    assert len(result.sectors) == 6
    assert len(result.spatial_performance) == 156
    assert result.diagnostics["active_lap_id"] == 3
    for field, filename, keys in TABLES:
        compare_csv(getattr(result, field), DATA / filename, keys)

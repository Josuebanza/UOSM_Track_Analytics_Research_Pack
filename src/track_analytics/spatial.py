"""Spatial alignment and reference-based telemetry analytics."""

import numpy as np

from .numerics import integrate_between


def _path_arrays(times, points):

    times = np.asarray(times, dtype=float)
    points = np.asarray(points, dtype=float)

    if (
        times.ndim != 1
        or len(times) < 2
        or points.shape != (len(times), 2)
        or not np.isfinite(times).all()
        or not np.isfinite(points).all()
        or np.any(np.diff(times) <= 0)
    ):
        raise ValueError(
            "Expected finite (N, 2) points "
            "and increasing times."
        )

    return times, points

def extract_path(times, points, start_s, end_s):

    times, points = _path_arrays(times, points)

    if not times[0] <= start_s < end_s <= times[-1]:

        raise ValueError("Invalid path boundaries.")

    inner = (
        (times > start_s)
        & (times < end_s)
    )

    path_times = np.concatenate([
        [start_s],
        times[inner],
        [end_s]
    ])

    path_points = np.column_stack([
        np.interp(
            path_times,
            times,
            points[:, j]
        )
        for j in range(2)
    ])

    return path_times, path_points

def build_reference(points):

    points = np.asarray(points, dtype=float)

    if (
        points.ndim != 2
        or points.shape[1] != 2
        or len(points) < 2
        or not np.isfinite(points).all()
    ):
        raise ValueError("Invalid reference points.")

    starts = points[:-1]

    vectors = np.diff(points, axis=0)

    lengths = np.linalg.norm(
        vectors,
        axis=1
    )

    # Remove zero-length segments
    valid = lengths > 1e-9

    starts = starts[valid]
    vectors = vectors[valid]
    lengths = lengths[valid]

    if not len(lengths):
        raise ValueError(
            "Reference has no nonzero segment."
        )

    cumulative = np.concatenate([
        [0.0],
        np.cumsum(lengths)
    ])

    return {
        "starts": starts,
        "vectors": vectors,
        "lengths": lengths,
        "s_start": cumulative[:-1],
        "total_length_m": float(cumulative[-1])
    }

def project_point_to_reference(point, reference):

    point = np.asarray(point, dtype=float)

    if (
        point.shape != (2,)
        or not np.isfinite(point).all()
    ):
        raise ValueError("Invalid projection point.")

    starts = reference["starts"]
    vectors = reference["vectors"]
    lengths = reference["lengths"]

    offsets = point - starts

    fractions = np.sum(
        offsets * vectors,
        axis=1
    ) / lengths ** 2

    fractions = np.clip(fractions, 0, 1)

    projected = (
        starts + fractions[:, None] * vectors
    )

    errors = np.linalg.norm(
        point - projected,
        axis=1
    )

    i = int(np.argmin(errors))

    return {
        "s_m": float(
            reference["s_start"][i]
            + fractions[i] * lengths[i]
        ),

        "distance_to_reference_m": float(
            errors[i]
        ),

        "projected_point": projected[i],

        "segment_index": i
    }

def match_path(times, points, reference):

    times, points = _path_arrays(times, points)

    projections = [

        project_point_to_reference(
            point,
            reference
        )

        for point in points
    ]

    raw_s = np.array([
        p["s_m"] for p in projections
    ])

    errors = np.array([
        p["distance_to_reference_m"]
        for p in projections
    ])

    anchored = raw_s.copy()

    anchored[0] = 0
    anchored[-1] = reference["total_length_m"]

    progress = np.maximum.accumulate(
        anchored
    )

    return {
        "elapsed_s": times.copy(),
        "raw_s_m": raw_s,
        "s_m": progress,
        "matching_error_m": errors,
        "backtracking_m": progress - anchored
    }

def progress_to_time(targets, progress, times):

    targets, progress, times = [

        np.asarray(x, dtype=float)

        for x in (targets, progress, times)
    ]

    if (
        targets.ndim != 1
        or progress.ndim != 1
        or times.shape != progress.shape
        or len(progress) < 2
        or not all(
            np.isfinite(x).all()
            for x in (targets, progress, times)
        )
        or np.any(np.diff(progress) < 0)
        or np.any(np.diff(times) <= 0)
        or progress[-1] <= progress[0]
        or np.any(targets < progress[0])
        or np.any(targets > progress[-1])
    ):
        raise ValueError(
            "Invalid progress, times or targets."
        )

    result = []

    for target in targets:

        if target == progress[0]:

            result.append(times[0])
            continue

        if target == progress[-1]:

            result.append(times[-1])
            continue

        j = np.searchsorted(
            progress,
            target,
            side="left"
        )

        fraction = (
            (target - progress[j - 1])
            / (progress[j] - progress[j - 1])
        )

        target_time = (
            times[j - 1]
            + fraction * (
                times[j] - times[j - 1]
            )
        )

        result.append(target_time)

    return np.array(result)

def build_spatial_bins(
    matched,
    resolution_m=50.0
):

    if (
        not np.isfinite(resolution_m)
        or resolution_m <= 0
    ):
        raise ValueError(
            "Resolution must be positive."
        )

    progress = matched["s_m"]

    length = progress[-1]

    if progress[0] != 0 or length <= 0:

        raise ValueError(
            "Expected anchored progress."
        )

    edges = np.arange(
        0,
        length,
        resolution_m
    )

    edges = np.append(
        edges[edges < length],
        length
    )

    edge_times = progress_to_time(
        edges,
        progress,
        matched["elapsed_s"]
    )

    if np.any(np.diff(edge_times) <= 0):

        raise ValueError(
            "Spatial bins must have positive duration."
        )

    return edges, edge_times

def analyze_spatial_bins(
    matched,
    telemetry_times,
    power_W,
    resolution_m=50.0
):

    edges, edge_times = build_spatial_bins(
        matched,
        resolution_m
    )

    records = []

    for i in range(len(edges) - 1):

        a, b = map(
            float,
            edge_times[i:i + 2]
        )

        s0, s1 = map(
            float,
            edges[i:i + 2]
        )

        duration = b - a

        energy_J = float(
            integrate_between(
                telemetry_times,
                power_W,
                a,
                b
            )
        )

        records.append({

            "bin_id": i + 1,

            "start_m": s0,
            "end_m": s1,

            "length_m": s1 - s0,

            "start_s": a,
            "end_s": b,

            "duration_s": duration,

            "energy_Wh": energy_J / 3600,

            "mean_power_W": energy_J / duration
        })

    return records


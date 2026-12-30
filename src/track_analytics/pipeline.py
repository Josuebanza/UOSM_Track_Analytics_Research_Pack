"""Offline orchestration. No I/O, plotting, API or global state."""
from dataclasses import dataclass, field, asdict
import math
import numpy as np

from .telemetry import TelemetrySession
from .track import Track
from .geometry import gps_to_xy
from .gates import detect_forward_crossings
from .race import RaceEngine
from .energy import analyze_interval
from .spatial import (extract_path, build_reference, match_path, analyze_spatial_bins)
from .driving import build_phase_intervals, summarize_phases
from .physics import analyze_vehicle_interval


@dataclass(frozen=True)
class AnalysisConfig:
    min_lap_distance_m: float
    max_lap_distance_m: float
    min_lap_duration_s: float
    max_lap_duration_s: float
    spatial_resolution_m: float = 50.0
    max_matching_error_m: float = 15.0
    max_backtracking_m: float = 5.0
    coast_power_W: float = 20.0
    propulsion_power_W: float = 100.0
    stationary_speed_kmh: float = 2.0
    max_telemetry_gap_s: float | None = None
    include_spatial: bool = True

    def __post_init__(self):
        for lo, hi in ((self.min_lap_distance_m, self.max_lap_distance_m),
                       (self.min_lap_duration_s, self.max_lap_duration_s),
                       (self.coast_power_W, self.propulsion_power_W)):
            if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi):
                raise ValueError("Expected positive ordered limits")
        for value in (self.spatial_resolution_m, self.max_matching_error_m,
                      self.max_backtracking_m, self.stationary_speed_kmh):
            if not math.isfinite(value) or value < 0:
                raise ValueError("Invalid analysis threshold")
        if self.spatial_resolution_m <= 0:
            raise ValueError("Spatial resolution must be positive")
        gap = self.max_telemetry_gap_s
        if gap is not None and (not math.isfinite(gap) or gap <= 0):
            raise ValueError("Invalid telemetry gap limit")


@dataclass
class SessionAnalytics:
    track_id: str
    gate_events: list[dict] = field(default_factory=list)
    laps: list[dict] = field(default_factory=list)
    sectors: list[dict] = field(default_factory=list)
    lap_performance: list[dict] = field(default_factory=list)
    sector_performance: list[dict] = field(default_factory=list)
    matching_quality: list[dict] = field(default_factory=list)
    spatial_performance: list[dict] = field(default_factory=list)
    driving_phases: list[dict] = field(default_factory=list)
    vehicle_dynamics: list[dict] = field(default_factory=list)
    provisional_sectors: list[dict] = field(default_factory=list)
    diagnostics: dict = field(default_factory=dict)
    # Internal scientific data; not a JSON DTO.
    reference_paths: dict = field(default_factory=dict, repr=False)
    matched_paths: dict = field(default_factory=dict, repr=False)


def _timing_rows(session, circuit, cfg, result):
    x, y = gps_to_xy(session.latitude_deg, session.longitude_deg,
                     circuit.origin.latitude_deg, circuit.origin.longitude_deg)
    points = np.column_stack([x, y])
    # Historical policy: retain the first observation of each unchanged position run.
    changed = np.r_[True, np.any(np.diff(points, axis=0) != 0, axis=1)]
    points, times = points[changed], session.elapsed_s[changed]
    result.diagnostics["gps_points"] = len(points)
    result.diagnostics["gps_policy"] = "consecutive_position_changes"
    for gate in circuit.gates:
        events = detect_forward_crossings(points, times, gate.c, gate.d,
                                         gate.direction, **asdict(circuit.detection_parameters))
        result.gate_events.extend({"gate_id": gate.gate_id, **e} for e in events)
    result.gate_events.sort(key=lambda e: e["crossing_time_s"])
    cumulative = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    engine = RaceEngine(circuit.gate_sequence)
    valid_laps = []
    for event in result.gate_events:
        lap = engine.update(event["gate_id"], event["crossing_time_s"])
        if lap is None:
            continue
        distance = float(np.interp(lap.end_s, times, cumulative) -
                         np.interp(lap.start_s, times, cumulative))
        distance_ok = cfg.min_lap_distance_m <= distance <= cfg.max_lap_distance_m
        duration_ok = cfg.min_lap_duration_s <= lap.duration_s <= cfg.max_lap_duration_s
        valid = lap.sequence_valid and distance_ok and duration_ok
        result.laps.append({"lap_id": lap.lap_id, "start_s": lap.start_s,
                            "end_s": lap.end_s, "duration_s": lap.duration_s,
                            "observed_sequence": lap.observed_sequence,
                            "sequence_valid": lap.sequence_valid,
                            "gps_distance_m": distance, "distance_plausible": distance_ok,
                            "duration_plausible": duration_ok, "lap_valid": valid})
        if valid:
            valid_laps.append(lap)
            result.sectors.extend({**asdict(s), "duration_s": s.duration_s} for s in lap.sectors)
    result.provisional_sectors = [{**asdict(s), "duration_s": s.duration_s}
                                  for s in engine.provisional_sectors]
    result.diagnostics.update(active_lap_id=engine.active_lap_id,
                              active_sector_id=engine.active_sector_id,
                              expected_gate=engine.expected_gate,
                              valid_laps=len(valid_laps))
    return times, points, valid_laps


def _gap_ok(session, cfg, a, b):
    if cfg.max_telemetry_gap_s is None:
        return True
    t = session.elapsed_s
    overlaps = (t[:-1] < b) & (t[1:] > a)
    return not np.any(np.diff(t)[overlaps] > cfg.max_telemetry_gap_s)


def _interval_metrics(session, cfg, result, valid_laps):
    t, v, p = session.elapsed_s, session.speed_ms, session.power_W
    if v is None or p is None:
        result.diagnostics["warnings"].append("Missing speed or power: full performance, driving and dynamics skipped")
        return
    distances = {r["lap_id"]: r["gps_distance_m"] for r in result.laps}
    for lap in valid_laps:
        if not _gap_ok(session, cfg, lap.start_s, lap.end_s):
            result.diagnostics["warnings"].append(f"Lap {lap.lap_id}: telemetry gap; performance skipped")
            continue
        m = analyze_interval(t, v, p, lap.start_s, lap.end_s)
        result.lap_performance.append({"lap_id": lap.lap_id,
                                       "gps_distance_m": distances[lap.lap_id], **asdict(m)})
        for s in lap.sectors:
            key = {"lap_id": lap.lap_id, "sector_id": s.sector_id}
            m = analyze_interval(t, v, p, s.start_s, s.end_s)
            result.sector_performance.append({**key, **asdict(m)})
            intervals = build_phase_intervals(t, v, p, s.start_s, s.end_s,
                                              coast_power_W=cfg.coast_power_W,
                                              propulsion_power_W=cfg.propulsion_power_W,
                                              stationary_speed_kmh=cfg.stationary_speed_kmh)
            result.driving_phases.extend({**key, **r} for r in summarize_phases(intervals))
            result.vehicle_dynamics.append({**key, **analyze_vehicle_interval(s.start_s, s.end_s, t, v, p)})


def _spatial_metrics(session, cfg, result, times, points, valid_laps):
    if not cfg.include_spatial or not valid_laps:
        return
    ref_lap = valid_laps[0]
    result.diagnostics["reference_lap_id"] = ref_lap.lap_id
    for sector in ref_lap.sectors:
        _, path = extract_path(times, points, sector.start_s, sector.end_s)
        try:
            result.reference_paths[sector.sector_id] = build_reference(path)
        except ValueError as exc:
            result.diagnostics["warnings"].append(f"Reference S{sector.sector_id}: {exc}")
    for lap in valid_laps:
        for sector in lap.sectors:
            ref = result.reference_paths.get(sector.sector_id)
            if ref is None:
                continue
            path_t, path_p = extract_path(times, points, sector.start_s, sector.end_s)
            matched = match_path(path_t, path_p, ref)
            key = {"lap_id": lap.lap_id, "sector_id": sector.sector_id}
            result.matched_paths[(lap.lap_id, sector.sector_id)] = matched
            error = float(matched["matching_error_m"].max())
            back = float(matched["backtracking_m"].max())
            acceptable = error <= cfg.max_matching_error_m and back <= cfg.max_backtracking_m
            result.matching_quality.append({**key, "max_error_m": error,
                "mean_error_m": float(matched["matching_error_m"].mean()),
                "max_backtracking_m": back, "is_acceptable": acceptable})
            if not acceptable:
                result.diagnostics["warnings"].append(f"Lap {lap.lap_id} S{sector.sector_id}: matching rejected")
                continue
            if session.power_W is None or not _gap_ok(session, cfg, sector.start_s, sector.end_s):
                continue
            try:
                rows = analyze_spatial_bins(matched, session.elapsed_s, session.power_W,
                                            cfg.spatial_resolution_m)
            except ValueError as exc:
                result.diagnostics["warnings"].append(f"Lap {lap.lap_id} S{sector.sector_id}: {exc}")
                continue
            result.spatial_performance.extend({**key, **r} for r in rows)


def analyze_session(session: TelemetrySession, circuit: Track,
                    config: AnalysisConfig) -> SessionAnalytics:
    result = SessionAnalytics(circuit.track_id)
    result.diagnostics.update(telemetry_rows=len(session.elapsed_s),
                              max_observed_telemetry_gap_s=float(np.diff(session.elapsed_s).max()),
                              config=asdict(config), warnings=[])
    if config.max_telemetry_gap_s is None:
        result.diagnostics["warnings"].append("No maximum telemetry gap configured; interpolation may span missing observations")
    times, points, valid_laps = _timing_rows(session, circuit, config, result)
    if not valid_laps:
        result.diagnostics["warnings"].append("No experimentally valid completed lap")
        return result
    _interval_metrics(session, config, result, valid_laps)
    _spatial_metrics(session, config, result, times, points, valid_laps)
    return result

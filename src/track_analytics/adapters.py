"""Adapter for the normalized historical CSV, not the raw V1 or V2 format."""
import csv
from pathlib import Path
from .telemetry import TelemetrySession


def load_normalized_csv(path: str | Path) -> TelemetrySession:
    required = {"elapsed_s": "elapsed_s", "gps_latitude": "latitude_deg",
                "gps_longitude": "longitude_deg"}
    optional = {"speed_ms": "speed_ms", "power_W": "power_W"}
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        names = reader.fieldnames or []
        if len(names) != len(set(names)):
            raise ValueError("Duplicate CSV headers")
        missing = set(required) - set(names)
        if missing:
            raise ValueError(f"Missing CSV columns: {sorted(missing)}")
        mapping = {**required, **{k: v for k, v in optional.items() if k in names}}
        values = {v: [] for v in mapping.values()}
        for row in reader:
            for source, target in mapping.items():
                try:
                    values[target].append(float(row[source]))
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"Invalid {source} at CSV line {reader.line_num}") from exc
    return TelemetrySession(**values)

"""Canonical offline telemetry contract. All arrays share one time axis."""
from dataclasses import dataclass
import numpy as np


def _vector(value, name):
    a = np.array(value, dtype=float, copy=True)
    if a.ndim != 1 or not np.isfinite(a).all():
        raise ValueError(f"{name}: expected a finite 1D array")
    a.setflags(write=False)
    return a


@dataclass(frozen=True)
class TelemetrySession:
    elapsed_s: np.ndarray
    latitude_deg: np.ndarray
    longitude_deg: np.ndarray
    speed_ms: np.ndarray | None = None
    power_W: np.ndarray | None = None

    def __post_init__(self):
        for name in ("elapsed_s", "latitude_deg", "longitude_deg",
                     "speed_ms", "power_W"):
            value = getattr(self, name)
            if value is None and name in ("speed_ms", "power_W"):
                continue
            a = _vector(value, name)
            if name == "elapsed_s":
                if len(a) < 2 or a[0] < 0 or np.any(np.diff(a) <= 0):
                    raise ValueError("Expected at least two increasing elapsed times")
            elif a.shape != self.elapsed_s.shape:
                raise ValueError(f"{name}: shape mismatch")
            object.__setattr__(self, name, a)
        if np.any(np.abs(self.latitude_deg) > 90) or np.any(np.abs(self.longitude_deg) > 180):
            raise ValueError("GPS coordinates outside geographic bounds")
        if self.speed_ms is not None and np.any(self.speed_ms < 0):
            raise ValueError("Speed must be non-negative")

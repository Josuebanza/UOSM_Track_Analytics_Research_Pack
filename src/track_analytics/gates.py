"""Stateful virtual gate crossing detection."""

from dataclasses import dataclass, asdict
from enum import IntEnum

import numpy as np

from numpy.typing import ArrayLike

from .geometry import (
    segment_intersection,
    dot_product,
    interpolate_time
)

class Side(IntEnum):

    BEFORE = -1
    NEAR_GATE = 0
    AFTER = 1

@dataclass(frozen=True)
class CrossingEvent:

    point_index: int
    fraction: float

    crossing_time_s: float
    confirmed_at_s: float

    x_m: float
    y_m: float

    gps_interval_s: float

class GateDetector:

    def __init__(
        self,
        gate_c: ArrayLike,
        gate_d: ArrayLike,
        direction: ArrayLike,
        band_m: float = 1.0,
        max_interval_s: float = 2.5
    ):

        self._c = np.array(
            gate_c, dtype=float, copy=True
        )

        self._d = np.array(
            gate_d, dtype=float, copy=True
        )

        self._direction = np.array(
            direction, dtype=float, copy=True
        )

        for vector in (
            self._c,
            self._d,
            self._direction
        ):

            if (
                vector.shape != (2,)
                or not np.isfinite(vector).all()
            ):
                raise ValueError(
                    "Gate vectors must contain "
                    "two finite coordinates."
                )

        if np.linalg.norm(self._d - self._c) <= 1e-9:
            raise ValueError(
                "Gate endpoints must be distinct."
            )

        if not np.isclose(
            np.linalg.norm(self._direction),
            1.0,
            rtol=0,
            atol=1e-8
        ):
            raise ValueError(
                "Direction must be a unit vector."
            )

        if (
            not np.isfinite(band_m)
            or band_m < 0
            or not np.isfinite(max_interval_s)
            or max_interval_s <= 0
        ):
            raise ValueError(
                "Invalid detection thresholds."
            )

        self._center = (
            self._c + self._d
        ) / 2

        self._band = band_m
        self._max_interval = max_interval_s

        self.reset()
        
    def reset(self):

        self._previous_point = None
        self._previous_time = None

        self._anchor_side = None
        self._candidate = None

        self._gap = False
        self._index = -1

    def _side(self, point):

        distance = dot_product(
            point - self._center,
            self._direction
        )

        if distance < -self._band:
            return Side.BEFORE

        if distance > self._band:
            return Side.AFTER

        return Side.NEAR_GATE
    
    def update(
        self,
        point: ArrayLike,
        time_s: float
    ) -> CrossingEvent | None:

        point = np.array(
            point, dtype=float, copy=True
        )

        time_s = float(time_s)

        # 1. Validate incoming GPS sample
        if (
            point.shape != (2,)
            or not np.isfinite(point).all()
            or not np.isfinite(time_s)
        ):
            raise ValueError("Invalid GPS sample.")

        if (
            self._previous_time is not None
            and time_s <= self._previous_time
        ):
            raise ValueError(
                "GPS timestamps must be "
                "strictly increasing."
            )

        self._index += 1

        side = self._side(point)

        # 2. Search for a candidate intersection
        if self._anchor_side == Side.BEFORE:

            dt = time_s - self._previous_time

            if dt > self._max_interval:

                self._gap = True
                self._candidate = None

            if not self._gap:

                result = segment_intersection(
                    self._previous_point,
                    point,
                    self._c,
                    self._d
                )

                if (
                    result is not None
                    and result["t"] > 1e-9
                    and dot_product(
                        point - self._previous_point,
                        self._direction
                    ) > 0
                ):

                    self._candidate = {
                        "point_index": self._index,

                        "fraction": result["t"],

                        "crossing_time_s": interpolate_time(
                            self._previous_time,
                            time_s,
                            result["t"]
                        ),

                        "x_m": float(
                            result["point"][0]
                        ),

                        "y_m": float(
                            result["point"][1]
                        ),

                        "gps_interval_s": dt
                    }

        # 3. Confirm or discard the candidate
        event = None

        if side != Side.NEAR_GATE:

            if (
                self._anchor_side == Side.BEFORE
                and side == Side.AFTER
                and not self._gap
                and self._candidate is not None
            ):

                event = CrossingEvent(
                    **self._candidate,
                    confirmed_at_s=time_s
                )

            self._anchor_side = side
            self._candidate = None
            self._gap = False

        # 4. Preserve state for the next observation
        self._previous_point = point
        self._previous_time = time_s

        return event
    

def detect_forward_crossings(
    points,
    times,
    gate_c,
    gate_d,
    direction,
    band_m=1.0,
    max_interval_s=2.5
):

    points = np.asarray(points, dtype=float)
    times = np.asarray(times, dtype=float)

    if (
        points.ndim != 2
        or points.shape[1] != 2
        or times.shape != (len(points),)
    ):
        raise ValueError(
            "Expected points (N, 2) and times (N,)."
        )

    detector = GateDetector(
        gate_c,
        gate_d,
        direction,
        band_m,
        max_interval_s
    )

    events = []

    for point, time in zip(points, times):

        event = detector.update(point, time)

        if event is not None:
            events.append(asdict(event))

    return events


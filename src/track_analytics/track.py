"""Validated domain model for a track configuration."""

from dataclasses import dataclass
from pathlib import Path

import json
import math
import numpy as np

from .geometry import EARTH_RADIUS_M


Point2D = tuple[float, float]

def _point2d(value) -> Point2D:

    array = np.asarray(value, dtype=float)

    if (
        array.shape != (2,)
        or not np.isfinite(array).all()
    ):
        raise ValueError(
            "Expected two finite coordinates."
        )

    return float(array[0]), float(array[1])

@dataclass(frozen=True)
class Origin:

    latitude_deg: float
    longitude_deg: float

    def __post_init__(self):

        if not -90 < self.latitude_deg < 90:
            raise ValueError(
                "Invalid latitude for local projection."
            )

        if not -180 <= self.longitude_deg <= 180:
            raise ValueError(
                "Invalid longitude."
            )

@dataclass(frozen=True)
class DetectionParameters:

    band_m: float
    max_interval_s: float

    def __post_init__(self):

        if (
            not math.isfinite(self.band_m)
            or self.band_m < 0
            or not math.isfinite(self.max_interval_s)
            or self.max_interval_s <= 0
        ):
            raise ValueError(
                "Invalid detection parameters."
            )
            
@dataclass(frozen=True)
class Gate:

    gate_id: str

    center: Point2D
    c: Point2D
    d: Point2D
    direction: Point2D

    width_m: float

    def __post_init__(self):

        if (
            not isinstance(self.gate_id, str)
            or not self.gate_id.strip()
        ):
            raise ValueError(
                "Gate ID must not be empty."
            )

        for name in (
            "center", "c", "d", "direction"
        ):

            object.__setattr__(
                self,
                name,
                _point2d(getattr(self, name))
            )

        c = np.asarray(self.c)
        d = np.asarray(self.d)

        direction = np.asarray(self.direction)

        segment = d - c

        length = np.linalg.norm(segment)

        # Validate width
        if (
            not math.isfinite(self.width_m)
            or self.width_m <= 0
        ):
            raise ValueError("Invalid gate width.")

        if length <= 1e-9 or not np.isclose(
            length,
            self.width_m,
            rtol=0,
            atol=1e-6
        ):
            raise ValueError(
                "Gate width does not match endpoints."
            )

        # Validate center
        if not np.allclose(
            self.center,
            (c + d) / 2,
            rtol=0,
            atol=1e-6
        ):
            raise ValueError(
                "Gate center does not match endpoints."
            )

        # Validate direction length
        if not np.isclose(
            np.linalg.norm(direction),
            1,
            rtol=0,
            atol=1e-8
        ):
            raise ValueError(
                "Direction must be a unit vector."
            )

        # Validate perpendicular direction
        if not np.isclose(
            np.dot(segment / length, direction),
            0,
            rtol=0,
            atol=1e-8
        ):
            raise ValueError(
                "Direction must be perpendicular to gate."
            )

@dataclass(frozen=True)
class Sector:

    sector_id: int
    start_gate: str
    end_gate: str

@dataclass(frozen=True)
class Track:

    track_id: str

    projection: str
    origin: Origin
    earth_radius_m: float

    reference_length_m: float

    gate_sequence: tuple[str, ...]

    detection_parameters: DetectionParameters

    gates: tuple[Gate, ...]

    def __post_init__(self):

        object.__setattr__(
            self, "gates", tuple(self.gates)
        )

        object.__setattr__(
            self,
            "gate_sequence",
            tuple(self.gate_sequence)
        )

        if (
            not isinstance(self.track_id, str)
            or not self.track_id.strip()
        ):
            raise ValueError(
                "Track ID must not be empty."
            )

        if (
            self.projection != "local_equirectangular"
            or self.earth_radius_m != EARTH_RADIUS_M
        ):
            raise ValueError(
                "Unsupported projection configuration."
            )

        if (
            not math.isfinite(self.reference_length_m)
            or self.reference_length_m <= 0
        ):
            raise ValueError(
                "Invalid reference length."
            )

        ids = [
            gate.gate_id
            for gate in self.gates
        ]

        sequence = self.gate_sequence

        if (
            len(ids) < 2
            or len(set(ids)) != len(ids)
        ):
            raise ValueError(
                "Expected at least two unique gates."
            )

        if (
            len(sequence) != len(ids) + 1
            or sequence[0] != sequence[-1]
            or set(sequence[:-1]) != set(ids)
        ):
            raise ValueError(
                "Expected a closed sequence "
                "visiting each gate once."
            )

    @property
    def sectors(self) -> tuple[Sector, ...]:

        return tuple(
            Sector(i, start, end)

            for i, (start, end) in enumerate(
                zip(
                    self.gate_sequence,
                    self.gate_sequence[1:]
                ),
                start=1
            )
        )
        
    def get_gate(self, gate_id: str) -> Gate:

        for gate in self.gates:

            if gate.gate_id == gate_id:
                return gate

        raise KeyError(gate_id)
    
    @classmethod
    def from_dict(cls, raw: dict) -> "Track":

        try:

            return cls(
                track_id=raw["track_id"],

                projection=raw["projection"],

                origin=Origin(**raw["origin"]),

                earth_radius_m=raw["earth_radius_m"],

                reference_length_m=raw[
                    "reference_length_m"
                ],

                gate_sequence=tuple(
                    raw["gate_sequence"]
                ),

                detection_parameters=DetectionParameters(
                    **raw["detection_parameters"]
                ),

                gates=tuple(
                    Gate(**gate)
                    for gate in raw["gates"]
                )
            )

        except (KeyError, TypeError) as exc:

            raise ValueError(
                "Invalid track configuration."
            ) from exc
            
    @classmethod
    def load(cls, path: str | Path) -> "Track":

        with open(
            path,
            encoding="utf-8"
        ) as file:

            return cls.from_dict(
                json.load(file)
            )


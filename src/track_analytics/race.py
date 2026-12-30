"""Incremental lap and sector timing engine."""

from dataclasses import dataclass
import math

@dataclass(frozen=True)
class SectorTiming:

    lap_id: int
    sector_id: int

    start_gate: str
    end_gate: str

    start_s: float
    end_s: float

    @property
    def duration_s(self) -> float:

        return self.end_s - self.start_s
    
@dataclass(frozen=True)
class LapTiming:

    lap_id: int

    start_s: float
    end_s: float

    observed_sequence: tuple[str, ...]

    sequence_valid: bool

    sectors: tuple[SectorTiming, ...]

    @property
    def duration_s(self) -> float:

        return self.end_s - self.start_s
    

class RaceEngine:

    def __init__(
        self,
        gate_sequence: tuple[str, ...]
    ):

        self._sequence = tuple(gate_sequence)

        if (
            len(self._sequence) < 3

            or self._sequence[0] != self._sequence[-1]

            or len(set(self._sequence[:-1]))
            != len(self._sequence) - 1
        ):

            raise ValueError(
                "Expected a closed sequence "
                "of unique gates."
            )

        self._start_gate = self._sequence[0]

        self.reset()

    def reset(self):

        self._lap_id = 1

        self._observed: list[tuple[str, float]] = []

        self._last_time = None
    
    @property
    def active_lap_id(self) -> int | None:

        return (
            self._lap_id
            if self._observed
            else None
        )

    @property
    def _observed_sequence(self) -> tuple[str, ...]:

        return tuple(
            gate
            for gate, _ in self._observed
        )

    @property
    def active_sector_id(self) -> int | None:

        n = len(self._observed)

        if (
            n
            and self._observed_sequence
            == self._sequence[:n]
        ):

            return n

        return None

    @property
    def expected_gate(self) -> str:

        n = self.active_sector_id

        return (
            self._sequence[n]
            if n is not None
            else self._start_gate
        )
        
    def _build_sectors(self) -> tuple[SectorTiming, ...]:

        return tuple(

            SectorTiming(
                lap_id=self._lap_id,
                sector_id=i,
                start_gate=a[0],
                end_gate=b[0],
                start_s=a[1],
                end_s=b[1]
            )

            for i, (a, b) in enumerate(

                zip(
                    self._observed,
                    self._observed[1:]
                ),

                start=1
            )
        )

    @property
    def provisional_sectors(
        self
    ) -> tuple[SectorTiming, ...]:

        return (
            self._build_sectors()
            if self.active_sector_id is not None
            else ()
        )
        
    def update(
        self,
        gate_id: str,
        crossing_time_s: float
    ) -> LapTiming | None:

        time_s = float(crossing_time_s)

        # 1. Validate incoming event

        if gate_id not in self._sequence:

            raise ValueError("Unknown gate.")

        if not math.isfinite(time_s) or (
            self._last_time is not None
            and time_s <= self._last_time
        ):

            raise ValueError(
                "Crossing times must be "
                "finite and increasing."
            )

        self._last_time = time_s

        # 2. Wait for the first start gate

        if not self._observed:

            if gate_id == self._start_gate:

                self._observed = [
                    (gate_id, time_s)
                ]

            return None

        # 3. Record the incoming event

        self._observed.append(
            (gate_id, time_s)
        )

        # 4. Continue until the start gate returns

        if gate_id != self._start_gate:

            return None

        # 5. Validate the completed lap

        observed = self._observed_sequence

        valid = observed == self._sequence

        lap = LapTiming(

            lap_id=self._lap_id,

            start_s=self._observed[0][1],

            end_s=time_s,

            observed_sequence=observed,

            sequence_valid=valid,

            sectors=(
                self._build_sectors()
                if valid
                else ()
            )
        )

        # 6. Start the next lap

        self._lap_id += 1

        self._observed = [
            (gate_id, time_s)
        ]

        return lap
    

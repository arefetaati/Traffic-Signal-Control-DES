"""Small event-scheduling DES for an isolated two-approach fixed-time intersection.

Version 1: supplied arrival times + supplied discharge-headway sampler.
No random traffic generation or queue-responsive controller yet.

Boundary policy: signal phase changes are processed before departures at equal
simulation times, so a crossing exactly at green end is NOT permitted.
When green ends, its unfinished departure is canceled and will be restarted
with a fresh headway at the approach's next green.
"""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import isfinite
from typing import Callable, Iterable


@dataclass(frozen=True)
class Arrival:
    time: float
    approach: str
    vehicle_id: str


@dataclass(frozen=True)
class FixedTimePlan:
    green_a: float
    green_b: float
    yellow: float = 5.0
    all_red: float = 1.0

    def __post_init__(self):
        durations = (self.green_a, self.green_b, self.yellow, self.all_red)
        if not all(isfinite(x) and x > 0 for x in durations):
            raise ValueError("All signal durations must be finite and positive")

    @property
    def cycle(self) -> float:
        return self.green_a + self.green_b + 2 * (self.yellow + self.all_red)


@dataclass(frozen=True)
class LogEntry:
    time: float
    event: str
    detail: str
    phase: str
    queue_a: int
    queue_b: int


@dataclass
class Result:
    horizon: float
    tts: float
    departures: dict[str, float]
    sojourns: dict[str, float]
    remaining: dict[str, list[str]]
    arrived_count: int
    departed_count: int
    log: list[LogEntry]


class FixedTimeDES:
    """Deterministic event scheduler, supporting pluggable positive headways.

    Tie order is: signal transition (0), valid departure (1), arrival (2).
    Runs from empty queues at t=0. Arrivals require 0 <= time < horizon.
    TTS integrates number of queued vehicles up to the fixed horizon.
    """

    PRIORITY = {"signal": 0, "departure": 1, "arrival": 2}

    def __init__(self, plan: FixedTimePlan, sample_headway: Callable[[str], float]):
        self.plan = plan
        self.sample_headway = sample_headway

    def run(self, arrivals: Iterable[Arrival], horizon: float) -> Result:
        if not isfinite(horizon) or horizon <= 0:
            raise ValueError("Horizon must be finite and positive")

        arrivals = list(arrivals)
        ids = set()
        for vehicle in arrivals:
            if (vehicle.approach not in ("A", "B") or
                not isfinite(vehicle.time) or
                not (0 <= vehicle.time < horizon) or
                vehicle.vehicle_id in ids):
                raise ValueError(f"Invalid or duplicated arrival: {vehicle!r}")
            ids.add(vehicle.vehicle_id)

        queues = {"A": deque(), "B": deque()}
        pending = {"A": False, "B": False}
        generation = {"A": 0, "B": 0}
        phase = "A_GREEN"
        heap = []
        sequence = count()
        log = []
        departures = {}
        sojourns = {}
        arrived_count = 0
        last_time = 0.0
        tts = 0.0

        def record(t, event, detail):
            log.append(LogEntry(t, event, detail, phase,
                                len(queues["A"]), len(queues["B"])))

        def schedule(t, kind, payload=None):
            if t <= horizon:
                heappush(heap, (t, self.PRIORITY[kind], next(sequence), kind, payload))

        def start_service(approach, t):
            if phase != approach + "_GREEN" or pending[approach] or not queues[approach]:
                return
            h = float(self.sample_headway(approach))
            if not isfinite(h) or h <= 0:
                raise ValueError("Sampled discharge headway must be finite and positive")
            pending[approach] = True
            schedule(t + h, "departure", (approach, generation[approach]))

        def next_phase(old):
            if old == "A_GREEN":
                return "A_YELLOW", self.plan.yellow
            if old == "A_YELLOW":
                return "ALL_RED_AFTER_A", self.plan.all_red
            if old == "ALL_RED_AFTER_A":
                return "B_GREEN", self.plan.green_b
            if old == "B_GREEN":
                return "B_YELLOW", self.plan.yellow
            if old == "B_YELLOW":
                return "ALL_RED_AFTER_B", self.plan.all_red
            return "A_GREEN", self.plan.green_a

        record(0.0, "INITIAL", "Intersection starts with empty queues")
        schedule(self.plan.green_a, "signal")
        for vehicle in arrivals:
            schedule(vehicle.time, "arrival", vehicle)

        while heap:
            t, _, _, kind, payload = heappop(heap)
            tts += (t - last_time) * (len(queues["A"]) + len(queues["B"]))
            last_time = t

            if kind == "signal":
                if phase.endswith("_GREEN"):
                    active = phase[0]
                    if pending[active]:
                        record(t, "CANCEL", f"Unfinished {active} departure canceled")
                    generation[active] += 1
                    pending[active] = False
                phase, duration = next_phase(phase)
                record(t, "SIGNAL", f"Phase becomes {phase}")
                schedule(t + duration, "signal")
                if phase.endswith("_GREEN"):
                    start_service(phase[0], t)

            elif kind == "arrival":
                queues[payload.approach].append(payload)
                arrived_count += 1
                record(t, "ARRIVAL", payload.vehicle_id)
                start_service(payload.approach, t)

            elif kind == "departure":
                approach, event_generation = payload
                if (event_generation != generation[approach] or
                    phase != approach + "_GREEN"):
                    continue  # canceled event retained in the heap, but ignored
                pending[approach] = False
                vehicle = queues[approach].popleft()
                departures[vehicle.vehicle_id] = t
                sojourns[vehicle.vehicle_id] = t - vehicle.time
                record(t, "DEPARTURE", vehicle.vehicle_id)
                start_service(approach, t)

        tts += (horizon - last_time) * (len(queues["A"]) + len(queues["B"]))
        remaining = {a: [v.vehicle_id for v in queues[a]] for a in ("A", "B")}
        assert arrived_count == len(departures) + sum(map(len, remaining.values()))
        return Result(horizon, tts, departures, sojourns, remaining,
                      arrived_count, len(departures), log)

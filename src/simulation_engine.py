"""A simple two-road traffic intersection using discrete-event simulation (DES).

Fixed signal timings with either known or generated vehicle arrivals.
The queue-responsive controller will be added later.
"""

from collections import deque
from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import count
from math import isfinite


@dataclass
class Arrival:
    time: float       # When the vehicle reaches the stop line, in seconds
    approach: str     # "A" or "B"
    vehicle_id: str   # For example, "A1"


@dataclass
class FixedTimePlan:
    green_a: float
    green_b: float
    yellow: float = 5.0
    all_red: float = 1.0

    def __post_init__(self):
        values = [self.green_a, self.green_b, self.yellow, self.all_red]
        if any(not isfinite(x) or x <= 0 for x in values):
            raise ValueError("Signal durations must be positive numbers")


@dataclass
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
    departures: dict
    sojourns: dict
    remaining: dict
    arrived_count: int
    departed_count: int
    log: list


class FixedTimeDES:
    """Simulate fixed-time signals. Ties at green end are configurable."""

    def __init__(self, plan, sample_headway, allow_departure_at_green_end=False,
                 resume_interrupted_headway=False):
        self.plan = plan
        self.sample_headway = sample_headway
        # Default: the light changes before a departure at the same time.
        # Optional test: let that departure happen just before the light changes.
        if type(allow_departure_at_green_end) is not bool:
            raise ValueError("Green-end option must be True or False")
        self.allow_departure_at_green_end = allow_departure_at_green_end
        # False: draw a new headway next green (our original rule).
        # True: keep the unfinished part of the old headway (test only).
        if type(resume_interrupted_headway) is not bool:
            raise ValueError("Resume option must be True or False")
        self.resume_interrupted_headway = resume_interrupted_headway

    def run(self, arrivals, horizon):
        if not isfinite(horizon) or horizon <= 0:
            raise ValueError("The simulation horizon must be positive")

        arrivals = list(arrivals)
        vehicle_ids = set()
        for car in arrivals:
            if (car.approach not in ["A", "B"] or
                    not isfinite(car.time) or
                    car.time < 0 or car.time >= horizon or
                    car.vehicle_id in vehicle_ids):
                raise ValueError("Invalid arrival: " + str(car))
            vehicle_ids.add(car.vehicle_id)

        # Each road has its own first-in, first-out waiting line.
        queues = {"A": deque(), "B": deque()}
        phase = "A_GREEN"                # Initial traffic light state
        pending = {"A": False, "B": False}  # Is a departure already scheduled?
        pending_time = {"A": None, "B": None}  # When would it finish?
        remaining_headway = {"A": None, "B": None}  # Paused time, if any
        version = {"A": 0, "B": 0}       # Used to ignore canceled departures

        # Earliest permitted departure, based on spacing from the previous car.
        # None means no car has departed during the current green yet.
        next_free_time = {"A": None, "B": None}

        # Each event has: (time, priority, order, type, information).
        # If two events have the same time, priority chooses which goes first.
        # Normally green ends first. The optional sensitivity test reverses
        # only the order of signal changes and departures at exact ties.
        event_list = []
        event_order = count()
        if self.allow_departure_at_green_end:
            priority = {"departure": 0, "signal": 1, "arrival": 2}
        else:
            priority = {"signal": 0, "departure": 1, "arrival": 2}

        def schedule(time, kind, information=None):
            if time <= horizon:
                heappush(event_list, (time, priority[kind],
                                     next(event_order), kind, information))

        def headway(road):
            value = float(self.sample_headway(road))
            if not isfinite(value) or value <= 0:
                raise ValueError("Headway must be a positive finite number")
            return value

        log = []
        departures = {}
        sojourns = {}
        arrived_count = 0
        previous_time = 0.0
        tts = 0.0

        def record(time, event, detail):
            log.append(LogEntry(time, event, detail, phase,
                                len(queues["A"]), len(queues["B"])))

        def schedule_queued_departure(road, time):
            """If the light is green, schedule the first waiting car's exit."""
            if phase != road + "_GREEN":
                return
            if pending[road] or len(queues[road]) == 0:
                return

            # When a red-light queue first gets green, wait one full headway.
            # Otherwise use the spacing time set by the previous departure.
            if next_free_time[road] is None:
                next_free_time[road] = time + headway(road)
            departure_time = max(time, next_free_time[road])
            schedule(departure_time, "departure", (road, version[road]))
            pending[road] = True
            pending_time[road] = departure_time

        def get_next_phase(current):
            if current == "A_GREEN":
                return "A_YELLOW", self.plan.yellow
            if current == "A_YELLOW":
                return "ALL_RED_AFTER_A", self.plan.all_red
            if current == "ALL_RED_AFTER_A":
                return "B_GREEN", self.plan.green_b
            if current == "B_GREEN":
                return "B_YELLOW", self.plan.yellow
            if current == "B_YELLOW":
                return "ALL_RED_AFTER_B", self.plan.all_red
            return "A_GREEN", self.plan.green_a

        # Put the first signal change and every arrival in the event list.
        record(0.0, "START", "Both queues are empty")
        schedule(self.plan.green_a, "signal")
        for car in arrivals:
            schedule(car.time, "arrival", car)

        # Process the earliest event, then the next, until the horizon.
        while event_list:
            time, _, _, kind, information = heappop(event_list)

            # Between events, queue sizes stay constant; add area under Q(t).
            time_passed = time - previous_time
            tts += time_passed * (len(queues["A"]) + len(queues["B"]))
            previous_time = time

            if kind == "signal":
                if phase.endswith("_GREEN"):
                    road = phase[0]
                    # The old green is over. Cancel any unfinished departure.
                    # In the optional test, remember its remaining time.
                    if self.resume_interrupted_headway and pending[road]:
                        remaining_headway[road] = max(0.0, pending_time[road] - time)
                    else:
                        remaining_headway[road] = None
                    version[road] += 1
                    pending[road] = False
                    pending_time[road] = None
                    next_free_time[road] = None

                phase, duration = get_next_phase(phase)
                record(time, "SIGNAL", "Change to " + phase)
                schedule(time + duration, "signal")

                if phase.endswith("_GREEN"):
                    road = phase[0]
                    # A queue waiting through red normally gets a new headway.
                    # The optional test instead uses any paused time left over.
                    if queues[road]:
                        if remaining_headway[road] is not None:
                            next_free_time[road] = time + remaining_headway[road]
                            remaining_headway[road] = None
                        else:
                            next_free_time[road] = time + headway(road)
                        schedule_queued_departure(road, time)

            elif kind == "arrival":
                car = information
                road = car.approach
                arrived_count += 1

                # NEW RULE: A car arriving to an EMPTY queue on GREEN can
                # cross immediately if enough time has passed since the
                # previous departure. No artificial 2-second waiting time.
                light_is_green = phase == road + "_GREEN"
                queue_is_empty = len(queues[road]) == 0
                enough_spacing = (next_free_time[road] is None or
                                  time >= next_free_time[road])

                if light_is_green and queue_is_empty and enough_spacing:
                    departures[car.vehicle_id] = time
                    sojourns[car.vehicle_id] = 0.0
                    record(time, "FREE_FLOW", car.vehicle_id + " exits immediately")
                    # The next car must respect one sampled departure headway.
                    next_free_time[road] = time + headway(road)
                else:
                    # Red, yellow, a waiting queue, or insufficient spacing.
                    queues[road].append(car)
                    record(time, "ARRIVAL", car.vehicle_id + " joins queue")
                    schedule_queued_departure(road, time)

            elif kind == "departure":
                road, event_version = information
                # Ignore a departure canceled by an earlier green ending.
                if event_version != version[road] or phase != road + "_GREEN":
                    continue

                pending[road] = False
                pending_time[road] = None
                car = queues[road].popleft()
                departures[car.vehicle_id] = time
                sojourns[car.vehicle_id] = time - car.time
                record(time, "DEPARTURE", car.vehicle_id + " exits queue")

                # The following car must respect the next headway, even if
                # no car is waiting right now.
                next_free_time[road] = time + headway(road)
                schedule_queued_departure(road, time)

        # Vehicles still waiting at the horizon contribute to TTS.
        tts += (horizon - previous_time) * (len(queues["A"]) + len(queues["B"]))
        remaining = {road: [car.vehicle_id for car in queues[road]]
                     for road in ["A", "B"]}
        departed_count = len(departures)
        assert arrived_count == departed_count + len(remaining["A"]) + len(remaining["B"])
        return Result(horizon, tts, departures, sojourns, remaining,
                      arrived_count, departed_count, log)

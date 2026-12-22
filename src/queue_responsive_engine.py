"""A beginner-friendly queue-responsive traffic signal simulation.

The controller checks queue lengths once per second while a light is green.
At the decision boundary, departures at the exact time happen first.
Departures scheduled later are canceled and restart at a future green.
"""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import isfinite

from src.simulation_engine import LogEntry, Result


@dataclass
class QueueResponsivePlan:
    min_green: float = 10.0
    max_green: float = 60.0
    queue_difference: int = 2
    check_interval: float = 1.0
    yellow: float = 5.0
    all_red: float = 1.0

    # Keep the original rule for older experiments that do not name a model.
    qr_model: str = "original"

    def __post_init__(self):
        if self.qr_model not in ("QR-1", "QR-2", "original"):
            raise ValueError("Choose QR-1, QR-2 or original")
        times = [self.min_green, self.max_green, self.check_interval,
                 self.yellow, self.all_red]
        if any(not isfinite(x) or x <= 0 for x in times):
            raise ValueError("Signal times must be positive finite numbers")
        if self.max_green < self.min_green:
            raise ValueError("Maximum green must not be less than minimum green")
        if type(self.queue_difference) is not int or self.queue_difference < 1:
            raise ValueError("Queue difference must be a positive whole number")

    def should_switch(self, elapsed_green, current_queue, other_queue):
        """Return True when the green light should change to yellow."""

        # Give the current road at least its minimum green time.
        if elapsed_green < self.min_green:
            return False

        # Keep the green if nobody is waiting on the other road.
        if other_queue == 0:
            return False

        # All models switch if the current queue clears or time runs out.
        if current_queue == 0 or elapsed_green >= self.max_green:
            return True

        # QR-1 uses only the rules above.
        if self.qr_model == "QR-1":
            return False

        # QR-2 also switches when the other queue is at least 50% larger.
        # For example, switch with 10 cars here and 15 on the other road.
        if self.qr_model == "QR-2":
            return other_queue >= 1.5 * current_queue

        # The original model uses a fixed gap (two cars by default).
        return other_queue - current_queue >= self.queue_difference


class QueueResponsiveDES:
    """Run one intersection with two conflicting approaches, A and B."""

    def __init__(self, plan, sample_headway):
        self.plan = plan
        self.sample_headway = sample_headway

    def run(self, arrivals, horizon):
        if not isfinite(horizon) or horizon <= 0:
            raise ValueError("Simulation horizon must be positive")

        arrivals = list(arrivals)
        vehicle_ids = set()
        for car in arrivals:
            if (car.approach not in ("A", "B") or
                    not isfinite(car.time) or
                    car.time < 0 or car.time >= horizon or
                    car.vehicle_id in vehicle_ids):
                raise ValueError("Invalid arrival: " + str(car))
            vehicle_ids.add(car.vehicle_id)

        # Each road has its own first-in, first-out waiting queue.
        queues = {"A": deque(), "B": deque()}
        phase = "A_GREEN"
        green_started = 0.0
        # A pending departure is an exit scheduled for a future time.
        pending = {"A": False, "B": False}
        # Versions let us ignore canceled departures without removing heap items.
        version = {"A": 0, "B": 0}
        next_free_time = {"A": None, "B": None}

        # Inclusive green end: already due departures happen BEFORE a check.
        # A phase change happens BEFORE a newly arriving car at that time.
        priority = {"departure": 0, "signal": 1, "check": 2, "arrival": 3}
        event_list = []
        event_order = count()

        def schedule(time, kind, information=None):
            if time <= horizon:
                heappush(event_list, (time, priority[kind],
                                     next(event_order), kind, information))

        def sample(road):
            seconds = float(self.sample_headway(road))
            if not isfinite(seconds) or seconds <= 0:
                raise ValueError("Headway must be positive and finite")
            return seconds

        log = []
        departures = {}
        sojourns = {}
        arrived_count = 0
        previous_time = 0.0
        tts = 0.0

        def record(time, event, detail):
            log.append(LogEntry(time, event, detail, phase,
                                len(queues["A"]), len(queues["B"])))

        def schedule_departure(road, time):
            # Start serving a waiting car only when that road is green.
            if phase != road + "_GREEN" or pending[road] or not queues[road]:
                return
            if next_free_time[road] is None:
                next_free_time[road] = time + sample(road)

            departure_time = max(time, next_free_time[road])
            schedule(departure_time, "departure", (road, version[road]))
            pending[road] = True

        def begin_yellow(time):
            # End green NOW. Cancel any exit scheduled for a later time.
            # Due departures at exactly this time were already processed.
            nonlocal phase
            road = phase[0]
            version[road] += 1
            pending[road] = False
            phase = road + "_YELLOW"
            next_free_time[road] = None
            record(time, "SIGNAL", "Change to " + phase)
            schedule(time + self.plan.yellow, "signal")

        def begin_green(time, road):
            nonlocal phase, green_started
            phase = road + "_GREEN"
            green_started = time
            next_free_time[road] = None
            record(time, "SIGNAL", "Change to " + phase)

            # Cars that waited at red need a fresh headway to depart.
            if queues[road]:
                next_free_time[road] = time + sample(road)
                schedule_departure(road, time)

            # The controller examines both queues once per second.
            schedule(time + self.plan.check_interval, "check")

        # Begin with A green. The controller will decide when A green ends.
        record(0.0, "START", "A starts green; both queues empty")
        schedule(self.plan.check_interval, "check")
        for car in arrivals:
            schedule(car.time, "arrival", car)

        while event_list:
            time, _, _, kind, information = heappop(event_list)

            # Between events, queue lengths do not change.
            tts += (time - previous_time) * (
                len(queues["A"]) + len(queues["B"])
            )
            previous_time = time

            if kind == "signal":
                if phase == "A_YELLOW":
                    phase = "ALL_RED_AFTER_A"
                    record(time, "SIGNAL", "Change to " + phase)
                    schedule(time + self.plan.all_red, "signal")
                elif phase == "B_YELLOW":
                    phase = "ALL_RED_AFTER_B"
                    record(time, "SIGNAL", "Change to " + phase)
                    schedule(time + self.plan.all_red, "signal")
                elif phase == "ALL_RED_AFTER_A":
                    begin_green(time, "B")
                elif phase == "ALL_RED_AFTER_B":
                    begin_green(time, "A")

            elif kind == "arrival":
                car = information
                road = car.approach
                arrived_count += 1

                # A new car crosses immediately if its green queue is empty
                # and enough time has passed since the previous departure.
                green = phase == road + "_GREEN"
                empty = len(queues[road]) == 0
                spacing_ok = (next_free_time[road] is None or
                              time >= next_free_time[road])

                if green and empty and spacing_ok:
                    departures[car.vehicle_id] = time
                    sojourns[car.vehicle_id] = 0.0
                    record(time, "FREE_FLOW", car.vehicle_id + " exits immediately")
                    next_free_time[road] = time + sample(road)
                else:
                    queues[road].append(car)
                    record(time, "ARRIVAL", car.vehicle_id + " joins queue")
                    schedule_departure(road, time)

            elif kind == "departure":
                road, event_version = information
                # Ignore exits invalidated by an earlier phase change.
                if event_version != version[road] or phase != road + "_GREEN":
                    continue
                pending[road] = False
                car = queues[road].popleft()
                departures[car.vehicle_id] = time
                sojourns[car.vehicle_id] = time - car.time
                record(time, "DEPARTURE", car.vehicle_id + " exits queue")

                # Keep the ordinary headway rule. A check at this same time
                # will run next and can cancel a later scheduled departure.
                next_free_time[road] = time + sample(road)
                schedule_departure(road, time)

            elif kind == "check":
                if not phase.endswith("_GREEN"):
                    continue

                road = phase[0]
                other_road = "B" if road == "A" else "A"
                elapsed_green = time - green_started
                current_queue = len(queues[road])
                other_queue = len(queues[other_road])

                if self.plan.should_switch(elapsed_green, current_queue, other_queue):
                    record(time, "REQUEST", road + " requests phase change")
                    # Both controllers use the same inclusive end rule:
                    # a departure at time 'time' finished before this check,
                    # while a future scheduled departure must be restarted.
                    begin_yellow(time)
                else:
                    # Check the queues again one second later.
                    schedule(time + self.plan.check_interval, "check")

        # Cars still waiting at the horizon count toward TTS.
        tts += (horizon - previous_time) * (
            len(queues["A"]) + len(queues["B"])
        )
        remaining = {
            "A": [car.vehicle_id for car in queues["A"]],
            "B": [car.vehicle_id for car in queues["B"]],
        }
        departed_count = len(departures)
        assert arrived_count == departed_count + (
            len(remaining["A"]) + len(remaining["B"])
        )

        return Result(horizon, tts, departures, sojourns, remaining,
                      arrived_count, departed_count, log)

"""A beginner-friendly queue-responsive traffic signal simulation.

The controller checks queue lengths once per second while a light is green.
It never interrupts a car that already has a scheduled departure.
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

    def __post_init__(self):
        times = [self.min_green, self.max_green, self.check_interval,
                 self.yellow, self.all_red]
        if any(not isfinite(x) or x <= 0 for x in times):
            raise ValueError("Signal times must be positive finite numbers")
        if self.max_green < self.min_green:
            raise ValueError("Maximum green must not be less than minimum green")
        if type(self.queue_difference) is not int or self.queue_difference < 1:
            raise ValueError("Queue difference must be a positive whole number")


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
        switch_requested = False

        # A pending departure belongs to a waiting car already being served.
        pending = {"A": False, "B": False}
        next_free_time = {"A": None, "B": None}

        # If two events happen together, check queues AFTER arrivals/exits.
        priority = {"signal": 0, "departure": 1, "arrival": 2, "check": 3}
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
            if switch_requested:
                return

            if next_free_time[road] is None:
                next_free_time[road] = time + sample(road)

            departure_time = max(time, next_free_time[road])
            schedule(departure_time, "departure", road)
            pending[road] = True

        def begin_yellow(time):
            # This is called only when there is no unfinished crossing.
            nonlocal phase, switch_requested
            road = phase[0]
            phase = road + "_YELLOW"
            next_free_time[road] = None
            switch_requested = False
            record(time, "SIGNAL", "Change to " + phase)
            schedule(time + self.plan.yellow, "signal")

        def begin_green(time, road):
            nonlocal phase, green_started, switch_requested
            phase = road + "_GREEN"
            green_started = time
            switch_requested = False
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

                if green and empty and spacing_ok and not switch_requested:
                    departures[car.vehicle_id] = time
                    sojourns[car.vehicle_id] = 0.0
                    record(time, "FREE_FLOW", car.vehicle_id + " exits immediately")
                    next_free_time[road] = time + sample(road)
                else:
                    queues[road].append(car)
                    record(time, "ARRIVAL", car.vehicle_id + " joins queue")
                    schedule_departure(road, time)

            elif kind == "departure":
                road = information
                pending[road] = False
                car = queues[road].popleft()
                departures[car.vehicle_id] = time
                sojourns[car.vehicle_id] = time - car.time
                record(time, "DEPARTURE", car.vehicle_id + " exits queue")

                # Finish this car before obeying a requested phase change.
                if switch_requested:
                    begin_yellow(time)
                else:
                    next_free_time[road] = time + sample(road)
                    schedule_departure(road, time)

            elif kind == "check":
                if not phase.endswith("_GREEN") or switch_requested:
                    continue

                road = phase[0]
                other_road = "B" if road == "A" else "A"
                elapsed_green = time - green_started
                current_queue = len(queues[road])
                other_queue = len(queues[other_road])

                # Never change before minimum green or without other demand.
                can_switch = (elapsed_green >= self.plan.min_green and
                              other_queue > 0)

                # After minimum green, switch when the active queue is empty,
                # the other queue is larger by the chosen threshold, or
                # green has reached the maximum threshold.
                should_switch = (
                    current_queue == 0 or
                    other_queue - current_queue >= self.plan.queue_difference or
                    elapsed_green >= self.plan.max_green
                )

                if can_switch and should_switch:
                    record(time, "REQUEST", road + " requests phase change")
                    if pending[road]:
                        # Wait until this car has finished leaving.
                        switch_requested = True
                    else:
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

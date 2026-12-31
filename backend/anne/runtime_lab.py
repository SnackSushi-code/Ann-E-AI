"""Offline, fixed-cost fixture. Never dispatches a tool or accepts executable input."""

from enum import Enum, auto
from threading import Lock
from time import monotonic_ns


class Operation(Enum):
    COUNT = auto()
    WRITE = auto()
    NETWORK = auto()
    SHELL = auto()


class Outcome(Enum):
    DENIED = auto()
    EXHAUSTED = auto()
    TIMED_OUT = auto()
    COUNTED = auto()

    def __bool__(self):
        raise TypeError("Compare an explicit simulation outcome")


class NodeLab:
    """Controller-owned fixture. Keep controller methods outside worker reach."""

    SLOTS = 2
    CPU_UNITS = 3
    MEMORY_UNITS = 4
    TTL_NS = 30_000_000_000

    def __init__(self):
        self._lock = Lock()
        self._jobs = {}
        self._stopped = False

    def open_job(self):
        with self._lock:
            now = monotonic_ns()
            for key, (deadline, _, _) in list(self._jobs.items()):
                if now >= deadline:
                    del self._jobs[key]
            if self._stopped or len(self._jobs) >= self.SLOTS:
                return None
            ticket = object()
            self._jobs[ticket] = (now + self.TTL_NS, 0, 0)
            return ticket

    def cancel(self, ticket):
        with self._lock:
            return type(ticket) is object and self._jobs.pop(ticket, None) is not None

    def stop(self):
        with self._lock:
            self._stopped = True
            self._jobs.clear()

    def step(self, ticket, operation, resource, units):
        """Charge one simulated CPU tick and a cumulative memory reservation."""
        with self._lock:
            if type(ticket) is not object or ticket not in self._jobs:
                return Outcome.DENIED
            end, cpu, memory = self._jobs[ticket]
            if monotonic_ns() >= end:
                del self._jobs[ticket]
                return Outcome.TIMED_OUT
            if (
                operation is not Operation.COUNT
                or type(resource) is not str
                or resource != "fixture/sample"
                or type(units) is not int
                or units < 1
            ):
                return Outcome.DENIED
            if cpu >= self.CPU_UNITS or units > self.MEMORY_UNITS - memory:
                del self._jobs[ticket]
                return Outcome.EXHAUSTED
            self._jobs[ticket] = (end, cpu + 1, memory + units)
            return Outcome.COUNTED

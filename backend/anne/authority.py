"""Single-process synthetic authorization lab. No real operations or persistence."""

import secrets
from dataclasses import dataclass, field
from enum import Enum, auto
from functools import wraps
from threading import Lock
from time import monotonic_ns
from typing import NamedTuple

SECOND = 1_000_000_000
SESSION = 300 * SECOND
APPROVAL = 30 * SECOND


class Denied(Exception):
    """Generic refusal. Never include input values."""


class Role(Enum):
    ANNE = auto()
    CEO = auto()
    MANAGER = auto()
    WORKER = auto()


class Action(Enum):
    PREVIEW_SAMPLE = auto()
    SIMULATE_CHANGE = auto()


class Result(Enum):
    PREVIEWED = auto()
    SIMULATED = auto()


class Request(NamedTuple):
    node: str
    task: str
    action: Action
    target: str
    parameters: tuple[tuple[str, str], ...]
    context: str
    risk: str
    policy: int


@dataclass(frozen=True, slots=True, repr=False)
class Bootstrap:
    owner: bytes
    device: bytes
    recovery: bytes
    agents: dict[Role, bytes] = field(repr=False)


@dataclass(slots=True, repr=False)
class _Task:
    request: Request
    session: bytes
    holder: Role = Role.ANNE
    approval: bytes | None = None
    expiry: int = 0


def _require(condition):
    if not condition:
        raise Denied()


def _token():
    return secrets.token_bytes(32)


def _matches(value, expected):
    return type(value) is bytes and type(expected) is bytes and secrets.compare_digest(value, expected)


def _identifier(value):
    return type(value) is str and 1 <= len(value) <= 64 and value.isascii() and value.isalnum()


def _operation(method):
    """Serialize validation, state changes and minimal evidence before returning."""

    @wraps(method)
    def checked(self, *args, **kwargs):
        with self._lock:
            try:
                now = self._clock()
                _require(type(now) is int and now >= self._last)
                self._last = now
                result = method(self, *args, **kwargs)
            except Denied:
                self._events.append((method.__name__, "denied"))
                raise
            self._events.append((method.__name__, "accepted"))
            return result

    return checked


class Authority:
    """One synthetic owner, one enrolled device and one identity per role per node."""

    def __init__(self, node, *, clock=monotonic_ns):
        _require(_identifier(node))
        self._node = node
        self._clock = clock
        self._last = 0
        self._lock = Lock()
        self._events = []
        self._sessions = {}
        self._tasks = {}
        self._used = set()
        self._policy = 1
        self._recovery = None
        self._device = None
        self._owner = None
        self._agents = {}

    def events(self):
        with self._lock:
            return tuple(self._events)

    def _reset(self):
        self._sessions.clear()
        self._tasks.clear()
        self._owner = _token()
        self._device = _token()
        self._recovery = _token()
        self._agents = {role: _token() for role in Role}
        return Bootstrap(self._owner, self._device, self._recovery, self._agents.copy())

    @_operation
    def bootstrap(self):
        # Only the trusted test harness constructs and initializes a fresh instance.
        _require(self._recovery is None)
        return self._reset()

    @_operation
    def recover(self, recovery):
        _require(_matches(recovery, self._recovery))
        return self._reset()

    @_operation
    def login(self, owner, device):
        _require(_matches(owner, self._owner) and _matches(device, self._device))
        session = _token()
        self._sessions[session] = self._last + SESSION
        return session

    def _authenticate(self, session):
        _require(type(session) is bytes and self._sessions.get(session, 0) > self._last)

    @_operation
    def logout(self, session):
        self._authenticate(session)
        del self._sessions[session]

    @_operation
    def rotate_device(self, session):
        self._authenticate(session)
        self._device = _token()
        self._sessions.clear()
        self._tasks.clear()
        return self._device

    @_operation
    def rotate_agent(self, session, role):
        self._authenticate(session)
        _require(type(role) is Role)
        self._agents[role] = _token()
        self._tasks.clear()
        return self._agents[role]

    @_operation
    def revoke_device(self, session):
        self._authenticate(session)
        self._device = None
        self._sessions.clear()
        self._tasks.clear()

    @_operation
    def advance_policy(self, session):
        self._authenticate(session)
        self._policy += 1
        self._tasks.clear()
        return self._policy

    def _validate(self, request):
        _require(type(request) is Request)
        _require(_identifier(request.node) and request.node == self._node)
        _require(_identifier(request.task) and _identifier(request.context))
        _require(_identifier(request.target) and type(request.action) is Action)
        _require(type(request.policy) is int and request.policy == self._policy)
        risk = "routine" if request.action is Action.PREVIEW_SAMPLE else "consequential"
        _require(type(request.risk) is str and request.risk == risk)
        pairs = request.parameters
        _require(type(pairs) is tuple and len(pairs) <= 8)
        keys = []
        for pair in pairs:
            _require(type(pair) is tuple and len(pair) == 2 and all(map(_identifier, pair)))
            keys.append(pair[0])
        _require(keys == sorted(set(keys)))

    def _lookup(self, request):
        self._validate(request)
        task = self._tasks.get(request.task)
        _require(task is not None and task.request == request)
        self._authenticate(task.session)
        return task

    @_operation
    def assign(self, session, request):
        self._authenticate(session)
        self._validate(request)
        _require(request.task not in self._used)
        self._used.add(request.task)
        self._tasks[request.task] = _Task(request, session)

    @_operation
    def delegate(self, agent, request, recipient):
        task = self._lookup(request)
        _require(_matches(agent, self._agents[task.holder]))
        next_role = {Role.ANNE: Role.CEO, Role.CEO: Role.MANAGER, Role.MANAGER: Role.WORKER}
        _require(type(recipient) is Role and next_role.get(task.holder) is recipient)
        task.holder = recipient

    @_operation
    def cancel(self, session, task_id):
        self._authenticate(session)
        _require(_identifier(task_id) and task_id in self._tasks)
        del self._tasks[task_id]

    @_operation
    def approve(self, session, request):
        self._authenticate(session)
        task = self._lookup(request)
        _require(_matches(session, task.session) and task.holder is Role.WORKER)
        _require(request.action is Action.SIMULATE_CHANGE and task.approval is None)
        task.approval = _token()
        task.expiry = min(self._last + APPROVAL, self._sessions[session])
        return task.approval

    @_operation
    def simulate(self, worker, request, approval=None):
        task = self._lookup(request)
        _require(task.holder is Role.WORKER and _matches(worker, self._agents[Role.WORKER]))
        if request.action is Action.SIMULATE_CHANGE:
            _require(_matches(approval, task.approval) and self._last < task.expiry)
            result = Result.SIMULATED
        else:
            _require(approval is None)
            result = Result.PREVIEWED
        del self._tasks[request.task]
        return result

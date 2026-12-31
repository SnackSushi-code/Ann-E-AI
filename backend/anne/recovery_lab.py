"""Disposable node controller. Only synthetic events and a count survive a worker restart."""

import hashlib
import hmac
from secrets import token_bytes
from threading import Lock

from anne.runtime_lab import NodeLab, Operation, Outcome


class RecoveryLab:
    """Trusted fixture driver holds the owner reference and the independent audit tip."""

    LIMIT = 256

    def __init__(self, owner):
        if type(owner) is not object:
            raise ValueError("Expected synthetic owner")
        self._owner = owner
        self._lock = Lock()
        self._key = token_bytes(32)
        self._tip = bytes(32)
        self._events = ()
        self._worker = None
        self._fault = False
        self._count = 0
        self._latest = None
        self._record(b"boot")

    def _tag(self, data):
        return hmac.digest(self._key, data, hashlib.sha256)

    def _valid(self):
        if type(self._events) is not tuple or not 0 < len(self._events) <= self.LIMIT:
            return False
        tip = bytes(32)
        for event in self._events:
            if type(event) is not bytes or len(event) > 32:
                return False
            tip = self._tag(b"event" + tip + event)
        return hmac.compare_digest(tip, self._tip)

    def _halt(self):
        worker, self._worker = self._worker, None
        if worker is not None:
            worker.stop()

    def _record(self, event):
        try:
            if self._fault or len(self._events) >= self.LIMIT:
                raise ValueError
            if event != b"boot" and not self._valid():
                raise ValueError
            tip = self._tag(b"event" + self._tip + event)
            self._events += (event,)
            self._tip = tip
            return True
        except Exception:
            self._fault = True
            self._halt()
            return False

    def status(self):
        with self._lock:
            try:
                if not self._fault and self._valid():
                    return self._worker is None, self._count, self._events
            except Exception:
                pass
            self._fault = True
            self._halt()
            return True, None, ()

    def stop(self):
        with self._lock:
            self._halt()
            return self._record(b"stop")

    def restart(self):
        with self._lock:
            self._halt()
            return self._record(b"restart")

    def _deny(self):
        self._record(b"denied")
        return False

    def resume(self, owner):
        with self._lock:
            if owner is not self._owner or self._worker is not None:
                return self._deny()
            if not self._record(b"resume"):
                return False
            self._worker = NodeLab()
            return True

    def issue(self, owner):
        with self._lock:
            if owner is not self._owner or self._worker is None:
                self._deny()
                return None
            if not self._record(b"issue_attempt"):
                return None
            ticket = self._worker.open_job()
            if ticket is None:
                self._deny()
            return ticket

    def count(self, ticket):
        with self._lock:
            if self._worker is None:
                return self._deny()
            if not self._record(b"step_attempt"):
                return False
            if self._worker.step(ticket, Operation.COUNT, "fixture/sample", 1) is not Outcome.COUNTED:
                return self._deny()
            if not self._record(b"counted"):
                return False
            self._count += 1
            return True

    def _seal(self, body):
        try:
            return body + self._tag(b"snapshot" + body)
        except Exception:
            self._fault = True
            self._halt()
            return None

    def backup(self, owner):
        with self._lock:
            if owner is not self._owner or self._worker is None:
                self._deny()
                return None
            if not self._record(b"backup"):
                return None
            body = b"v1" + len(self._events).to_bytes(2) + self._count.to_bytes(4)
            self._latest = self._seal(body)
            return self._latest

    def restore(self, owner, image):
        with self._lock:
            if (
                owner is not self._owner
                or self._worker is not None
                or self._latest is None
                or type(image) is not bytes
                or len(image) != 40
                or image[:2] != b"v1"
                or not hmac.compare_digest(image, self._latest)
            ):
                return self._deny()
            sealed = self._seal(image[:8])
            if sealed is None or not hmac.compare_digest(image, sealed):
                return self._deny()
            if not self._record(b"restored"):
                return False
            self._count = int.from_bytes(image[4:8])
            self._latest = None
            return True

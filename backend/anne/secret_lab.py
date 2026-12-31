"""Synthetic lifecycle only. No external secrets, export, persistence or recovery."""

import logging
from threading import Lock

_LOG = logging.getLogger(__name__)


class DummyVault:
    """One trusted test controller per node. A handle has meaning only by identity."""

    def __init__(self):
        self._lock = Lock()
        self._active = None
        self._initialized = False

    def issue(self):
        with self._lock:
            if self._initialized:
                _LOG.info("issue_denied")
                return None
            self._active = object()
            self._initialized = True
            _LOG.info("issued")
            return self._active

    def _matches(self, handle):
        return self._active is not None and handle is self._active

    def rotate(self, handle):
        with self._lock:
            if not self._matches(handle):
                _LOG.info("rotation_denied")
                return None
            self._active = object()
            _LOG.info("rotated")
            return self._active

    def revoke(self, handle):
        with self._lock:
            if not self._matches(handle):
                _LOG.info("revocation_denied")
                return False
            self._active = None
            _LOG.info("revoked")
            return True

    def accepts(self, handle):
        with self._lock:
            accepted = self._matches(handle)
            _LOG.info("accepted" if accepted else "denied")
            return accepted

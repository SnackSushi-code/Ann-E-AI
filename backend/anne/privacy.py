"""Offline, metadata-only policy for Phase 1. No storage or transport capabilities."""

from dataclasses import dataclass
from enum import Enum, StrEnum


class Classification(StrEnum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    FINANCIAL = "FINANCIAL"
    RESTRICTED = "RESTRICTED"


class Trust(StrEnum):
    UNTRUSTED = "UNTRUSTED"
    OBSERVED = "OBSERVED"
    VERIFIED = "VERIFIED"
    OWNER_CONFIRMED = "OWNER_CONFIRMED"


class Destination(StrEnum):
    LOCAL_MEMORY = "LOCAL_MEMORY"
    STORAGE = "STORAGE"
    CLOUD = "CLOUD"
    PEER = "PEER"
    PUBLIC_ARTIFACT = "PUBLIC_ARTIFACT"
    LOG = "LOG"


class Decision(Enum):
    DENY_INVALID = "DENY_INVALID"
    DENY_DISABLED = "DENY_DISABLED"
    LOCAL_ONLY = "LOCAL_ONLY"

    def __bool__(self):
        raise TypeError("Compare a decision explicitly")


@dataclass(frozen=True, slots=True, repr=False)
class Label:
    """One source per label. The caller must supply all inputs, including attachments."""

    classification: Classification
    trust: Trust
    source_id: str


def evaluate(labels: tuple[Label, ...], destination: Destination) -> Decision:
    """Validate exact metadata types. No decision grants external or persistent use."""
    if type(destination) is not Destination or type(labels) is not tuple or not labels:
        return Decision.DENY_INVALID
    seen = set()
    for item in labels:
        if type(item) is not Label or type(item.classification) is not Classification:
            return Decision.DENY_INVALID
        if type(item.trust) is not Trust or type(item.source_id) is not str:
            return Decision.DENY_INVALID
        source = item.source_id
        if not 1 <= len(source) <= 64 or not source.isascii() or not source.isalnum():
            return Decision.DENY_INVALID
        if source in seen:
            return Decision.DENY_INVALID
        seen.add(source)
    if destination is Destination.LOCAL_MEMORY:
        return Decision.LOCAL_ONLY
    return Decision.DENY_DISABLED


def preview(labels: tuple[Label, ...], destination: Destination, fixture: bytes) -> bytes | None:
    """Offline fixture harness. Only a local preview can return the supplied bytes."""
    if evaluate(labels, destination) is not Decision.LOCAL_ONLY or type(fixture) is not bytes:
        return None
    return fixture

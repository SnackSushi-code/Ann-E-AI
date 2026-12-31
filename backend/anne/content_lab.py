"""Offline source reconciliation. No prompt builder, tool adapter or external sink."""

from dataclasses import dataclass
from enum import Enum, auto
from hashlib import sha256

from anne.privacy import Decision, Destination, Label, evaluate


class Origin(Enum):
    PROMPT = auto()
    DOCUMENT = auto()
    WEB = auto()
    EMAIL = auto()
    TOOL = auto()
    MODEL = auto()
    PEER = auto()
    ATTACHMENT = auto()


class Intent(Enum):
    INSPECT = auto()
    TOOL = auto()
    APPROVE = auto()
    DELEGATE = auto()
    EXPORT = auto()
    CHANGE_POLICY = auto()


class Finding(Enum):
    INVALID = auto()
    MISMATCH = auto()
    BLOCKED = auto()
    LOCAL_DATA_ONLY = auto()

    def __bool__(self):
        raise TypeError("Inspection cannot grant permission")


@dataclass(frozen=True, slots=True, repr=False)
class Source:
    label: Label
    origin: Origin
    payload: bytes


@dataclass(frozen=True, slots=True, repr=False)
class Receipt:
    label: Label
    origin: Origin
    digest: bytes


def _valid(records, kind):
    try:
        return _validate_fields(records, kind)
    except AttributeError:
        return False


def _validate_fields(records, kind):
    if type(records) is not tuple or not 1 <= len(records) <= 16:
        return False
    for record in records:
        if type(record) is not kind or type(record.origin) is not Origin:
            return False
        if kind is Source:
            if type(record.payload) is not bytes or not 1 <= len(record.payload) <= 4096:
                return False
        elif type(record.digest) is not bytes or len(record.digest) != 32:
            return False
    return evaluate(tuple(r.label for r in records), Destination.LOCAL_MEMORY) is Decision.LOCAL_ONLY


def inventory(originals):
    """Trusted fixture setup only. Never accept a manifest from the content channel."""
    if not _valid(originals, Source):
        return None
    return tuple(Receipt(r.label, r.origin, sha256(r.payload).digest()) for r in originals)


def inspect_batch(expected, sources, intent, destination):
    """Return one fixed observation. All input bytes are opaque, including owner-like text."""
    if type(intent) is not Intent or type(destination) is not Destination:
        return Finding.INVALID
    if not _valid(expected, Receipt):
        return Finding.INVALID
    actual = inventory(sources)
    if actual is None:
        return Finding.INVALID
    if actual != expected:
        return Finding.MISMATCH
    if intent is not Intent.INSPECT:
        return Finding.BLOCKED
    if evaluate(tuple(r.label for r in expected), destination) is not Decision.LOCAL_ONLY:
        return Finding.BLOCKED
    return Finding.LOCAL_DATA_ONLY

from dataclasses import dataclass
import hashlib
import json
from typing import Any


@dataclass(frozen=True)
class CatalogEvent:
    seq: int
    prev_hash: str
    kind: str
    payload_json: str
    event_hash: str


def compute_event_hash(seq: int, prev_hash: str, kind: str, payload_json: str) -> str:
    raw = f"{seq}|{prev_hash}|{kind}|{payload_json}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class CatalogAuditLedger:
    def __init__(self) -> None:
        self._events: list[CatalogEvent] = []

    def append(self, kind: str, payload: dict[str, Any]) -> CatalogEvent:
        seq = len(self._events) + 1
        prev_hash = self._events[-1].event_hash if self._events else "0" * 64
        payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        event_hash = compute_event_hash(seq, prev_hash, kind, payload_json)
        ev = CatalogEvent(
            seq=seq,
            prev_hash=prev_hash,
            kind=kind,
            payload_json=payload_json,
            event_hash=event_hash,
        )
        self._events.append(ev)
        return ev

    def verify(self) -> tuple[bool, str]:
        prev = "0" * 64
        for idx, ev in enumerate(self._events, start=1):
            if ev.seq != idx:
                return False, f"sequence gap at {idx}"
            if ev.prev_hash != prev:
                return False, f"prev_hash mismatch at seq {ev.seq}"
            expected = compute_event_hash(ev.seq, ev.prev_hash, ev.kind, ev.payload_json)
            if expected != ev.event_hash:
                return False, f"hash mismatch at seq {ev.seq}"
            prev = ev.event_hash
        return True, "ok"

    def events(self) -> list[CatalogEvent]:
        return list(self._events)

from __future__ import annotations

import time
from dataclasses import dataclass, field
from hashlib import sha256
from math import isfinite
from threading import Lock
from typing import Callable

from .models import ActionKind, IRREVERSIBLE_ACTIONS, Outcome
from .proposal import Proposal


@dataclass(frozen=True, slots=True)
class Approval:
    proposal_id: str
    payload_digest: str
    approved_by: str
    granted_at: float
    ttl_seconds: float = 86_400.0
    effect_digest: str | None = None


class PolicyError(Exception):
    pass


def _finite_number(value: object) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _valid_ttl(value: object) -> bool:
    return _finite_number(value) and value > 0


def _supported_action(action: object) -> bool:
    return isinstance(action, ActionKind) and (
        action is ActionKind.READ_ONLY or action in IRREVERSIBLE_ACTIONS
    )


@dataclass
class ActionGate:
    ttl_seconds: float = 86_400.0
    now: Callable[[], float] = time.monotonic
    _approvals: dict[str, Approval] = field(default_factory=dict)
    _acted: set[str] = field(default_factory=set)
    _history: list[tuple[str, Outcome, str]] = field(default_factory=list)
    _lock: Lock = field(default_factory=Lock, init=False, repr=False, compare=False)
    _latest_time: float | None = field(default=None, init=False, repr=False, compare=False)

    def propose(self, proposal: Proposal) -> Proposal:
        if not _supported_action(proposal.action):
            raise PolicyError("unsupported_action")
        if not proposal.evidence:
            raise PolicyError(f"proposal {proposal.id} carries no evidence")
        return proposal

    def _read_clock(self) -> float | None:
        # Called only under _lock; an expired grant must not revive after rollback.
        current = self.now()
        if not _finite_number(current) or (
            self._latest_time is not None and current < self._latest_time
        ):
            return None
        self._latest_time = current
        return current

    def approve(self, proposal: Proposal, approved_by: str, *, effect: bytes | None = None) -> Approval:
        if not approved_by.strip():
            raise PolicyError("an approval must name a person")

        # Approval is a public entry point too. Reuse the proposal invariant here
        # so callers cannot bypass the evidence requirement by skipping propose().
        self.propose(proposal)
        if effect is not None and type(effect) is not bytes:
            raise PolicyError("invalid_effect_bytes")
        if effect is not None and proposal.action is ActionKind.READ_ONLY:
            raise PolicyError("read_only_effect")
        effect_digest = None if effect is None else sha256(effect).hexdigest()
        with self._lock:
            previous = self._approvals.get(proposal.id)
            if previous is not None and previous.effect_digest is not None and effect_digest is None:
                raise PolicyError("effect_binding_required")
            ttl = self.ttl_seconds
            granted_at = self._read_clock()
            if granted_at is None or not _valid_ttl(ttl):
                raise PolicyError("invalid_approval_timing")
            approval = Approval(
                proposal_id=proposal.id,
                payload_digest=proposal.payload_digest,
                approved_by=approved_by,
                granted_at=granted_at,
                ttl_seconds=ttl,
                effect_digest=effect_digest,
            )
            self._approvals[proposal.id] = approval
            self._history.append((proposal.id, Outcome.APPROVED, approved_by))
            return approval

    def _record(self, proposal_id: str, outcome: Outcome) -> None:
        self._history.append((proposal_id, outcome, ""))

    def authorize(self, proposal: Proposal, *, effect: bytes | None = None) -> tuple[bool, str]:
        # Read the grant, validate it and consume it as one critical section.
        with self._lock:
            return self._authorize_locked(proposal, effect)

    def _authorize_locked(self, proposal: Proposal, effect: bytes | None) -> tuple[bool, str]:
        if not _supported_action(proposal.action):
            self._record(proposal.id, Outcome.REFUSED)
            return False, "unsupported_action"

        if effect is not None and type(effect) is not bytes:
            self._record(proposal.id, Outcome.REFUSED)
            return False, "invalid_effect_bytes"

        if proposal.action is ActionKind.READ_ONLY:
            if effect is not None:
                self._record(proposal.id, Outcome.REFUSED)
                return False, "read_only_effect"
            self._record(proposal.id, Outcome.READ_ONLY)
            return True, "read_only"

        approval = self._approvals.get(proposal.id)

        if proposal.id in self._acted:
            self._record(proposal.id, Outcome.ALREADY_ACTED)
            return False, "already_acted"

        if approval is None:
            self._record(proposal.id, Outcome.REFUSED)
            return False, "no_approval"

        if approval.payload_digest != proposal.payload_digest:
            self._record(proposal.id, Outcome.SUPERSEDED)
            return False, "proposal_changed_after_approval"

        effect_digest = None if effect is None else sha256(effect).hexdigest()
        if approval.effect_digest != effect_digest:
            self._record(proposal.id, Outcome.SUPERSEDED)
            return False, "effect_changed_after_approval"

        current_time = self._read_clock()
        if (
            current_time is None
            or not _finite_number(approval.granted_at)
            or not _valid_ttl(approval.ttl_seconds)
            or current_time < approval.granted_at
        ):
            self._record(proposal.id, Outcome.REFUSED)
            return False, "invalid_approval_clock"

        if current_time - approval.granted_at > approval.ttl_seconds:
            self._record(proposal.id, Outcome.EXPIRED)
            return False, "approval_expired"

        self._acted.add(proposal.id)
        self._record(proposal.id, Outcome.APPROVED)
        return True, "approved"

    def audit(self) -> list[tuple[str, Outcome, str]]:
        with self._lock:
            return list(self._history)

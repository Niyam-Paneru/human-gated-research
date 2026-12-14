import hashlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest

from research_gate import ActionGate, ActionKind, Evidence, Outcome, PolicyError, Proposal


def item(**changes):
    fields = dict(id="p1", claim_id="c1", action=ActionKind.CONTACT_THIRD_PARTY,
                  target="fixture", rationale="synthetic",
                  evidence=(Evidence("source", 1.0, "observed"),))
    return Proposal(**(fields | changes))


@pytest.mark.parametrize("body", [b"", b"draft\n", b"\x00\xff"])
def test_exact_bytes_required_and_consumed_once(body):
    gate = ActionGate()
    p = item()
    approval = gate.approve(p, "operator", effect=body)
    assert approval.effect_digest == hashlib.sha256(body).hexdigest()
    assert gate.authorize(p) == (False, "effect_changed_after_approval")
    assert gate.authorize(p, effect=body + b"!") == (False, "effect_changed_after_approval")
    assert gate.authorize(p, effect=body) == (True, "approved")
    assert gate.authorize(p, effect=body) == (False, "already_acted")


@pytest.mark.parametrize("bad", ["draft", bytearray(b"draft"), memoryview(b"draft"), 42])
def test_mutable_or_nonbyte_payloads_are_rejected(bad):
    gate = ActionGate()
    p = item()
    with pytest.raises(PolicyError, match="invalid_effect_bytes"):
        gate.approve(p, "operator", effect=bad)
    gate.approve(p, "operator", effect=b"draft")
    assert gate.authorize(p, effect=bad) == (False, "invalid_effect_bytes")
    assert gate.authorize(p, effect=b"draft") == (True, "approved")


def test_legacy_approval_cannot_authorize_supplied_bytes():
    gate = ActionGate()
    p = item()
    gate.approve(p, "operator")
    assert gate.authorize(p, effect=b"unreviewed") == (False, "effect_changed_after_approval")
    assert gate.authorize(p) == (True, "approved")


def test_bound_approval_cannot_be_downgraded_by_omitting_effect():
    gate = ActionGate()
    p = item()
    gate.approve(p, "operator", effect=b"reviewed")
    with pytest.raises(PolicyError, match="effect_binding_required"):
        gate.approve(p, "operator")
    assert gate.authorize(p, effect=b"reviewed") == (True, "approved")


def test_changed_target_still_requires_review():
    gate = ActionGate()
    p = item()
    gate.approve(p, "operator", effect=b"reviewed")
    assert gate.authorize(replace(p, target="other"), effect=b"reviewed") == (False, "proposal_changed_after_approval")
    assert gate.authorize(p, effect=b"reviewed") == (True, "approved")


def test_read_only_cannot_use_effect_approval_path():
    gate = ActionGate()
    p = item(action=ActionKind.READ_ONLY)
    with pytest.raises(PolicyError, match="read_only_effect"):
        gate.approve(p, "operator", effect=b"write")
    assert gate.authorize(p, effect=b"write") == (False, "read_only_effect")
    assert gate.authorize(p) == (True, "read_only")


def test_tied_evidence_keys_are_order_independent():
    a = Evidence("source", 1.0, "one", "group")
    b = Evidence("source", 1.0, "two", "group")
    assert item(evidence=(a, b)).payload_digest == item(evidence=(b, a)).payload_digest
    assert item(evidence=(a, a)).payload_digest != item(evidence=(a, b)).payload_digest


def test_bound_approval_race_allows_only_matching_bytes_once():
    gate = ActionGate()
    p = item()
    gate.approve(p, "operator", effect=b"approved")
    payloads = [b"changed", b"approved"] * 8
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda body: gate.authorize(p, effect=body), payloads))
    assert sum(ok for ok, _ in results) == 1
    assert all(not results[i][0] for i in range(0, len(results), 2))
    assert sum(outcome is Outcome.APPROVED for _, outcome, _ in gate.audit()) == 2

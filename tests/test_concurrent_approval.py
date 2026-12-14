from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, BrokenBarrierError

import pytest

from research_gate import ActionGate, ActionKind, Evidence, Outcome, PolicyError, Proposal


def item(action=ActionKind.CONTACT_THIRD_PARTY, **changes):
    fields = dict(id="p1", claim_id="c1", action=action, target="fixture", rationale="synthetic", evidence=(Evidence("source", 1.0, "observed"),))
    return Proposal(**(fields | changes))


def test_two_threads_cannot_consume_the_same_approval():
    rendezvous = Barrier(2)
    start = Barrier(2)

    def racing_clock():
        # Old gate samples time after checking _acted. Force both old workers
        # into that window. A serialized gate lets only one sample the clock.
        try:
            rendezvous.wait(timeout=1)
        except BrokenBarrierError:
            pass
        return 101.0

    gate = ActionGate(now=lambda: 100.0)
    proposal = item()
    gate.approve(proposal, "operator")
    gate.now = racing_clock

    def attempt():
        start.wait(timeout=5)
        return gate.authorize(proposal)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(attempt) for _ in range(2)]
        results = [future.result(timeout=5) for future in futures]
    assert sorted(results) == [(False, "already_acted"), (True, "approved")]
    assert [outcome for _, outcome, _ in gate.audit()] == [Outcome.APPROVED, Outcome.APPROVED, Outcome.ALREADY_ACTED]


def test_expired_approval_cannot_be_resurrected_by_clock_rollback():
    clock = [100.0]
    gate = ActionGate(ttl_seconds=30.0, now=lambda: clock[0])
    proposal = item()
    gate.approve(proposal, "operator")
    clock[0] = 131.0
    assert gate.authorize(proposal) == (False, "approval_expired")
    clock[0] = 120.0
    assert gate.authorize(proposal) == (False, "invalid_approval_clock")
    with pytest.raises(PolicyError, match="invalid_approval_timing"):
        gate.approve(item(id="p2"), "operator")
    clock[0] = 131.0
    assert gate.authorize(proposal) == (False, "approval_expired")


@pytest.mark.parametrize("action", ["read_only", "contact_third_party", "unsupported", None, []])
def test_only_explicit_action_members_are_supported(action):
    gate = ActionGate()
    malformed = item(action)
    assert gate.authorize(malformed) == (False, "unsupported_action")
    with pytest.raises(PolicyError, match="unsupported_action"):
        gate.approve(malformed, "operator")


@pytest.mark.parametrize("ttl", [False, 0.0, -1.0, float("nan"), float("inf"), 10**1000])
def test_invalid_ttl_is_rejected(ttl):
    gate = ActionGate(ttl_seconds=ttl, now=lambda: 100.0)
    with pytest.raises(PolicyError, match="invalid_approval_timing"):
        gate.approve(item(), "operator")
    assert gate.audit() == []


@pytest.mark.parametrize("clock", [True, float("nan"), float("inf"), float("-inf"), 10**1000])
def test_invalid_grant_clock_is_rejected(clock):
    gate = ActionGate(now=lambda: clock)
    with pytest.raises(PolicyError, match="invalid_approval_timing"):
        gate.approve(item(), "operator")
    assert gate.audit() == []


@pytest.mark.parametrize("later", [True, float("nan"), float("inf"), float("-inf"), 99.0, 10**1000])
def test_invalid_authorization_clock_is_rejected(later):
    clock = [100.0]
    gate = ActionGate(now=lambda: clock[0])
    gate.approve(item(), "operator")
    clock[0] = later
    assert gate.authorize(item()) == (False, "invalid_approval_clock")
    assert gate.audit()[-1] == ("p1", Outcome.REFUSED, "")


def test_exact_ttl_boundary_and_separate_approvals():
    clock = [100.0]
    gate = ActionGate(ttl_seconds=30.0, now=lambda: clock[0])
    first, second = item(), item(id="p2")
    gate.approve(first, "operator")
    gate.approve(second, "operator")
    clock[0] = 130.0
    assert gate.authorize(first) == (True, "approved")
    assert gate.authorize(second) == (True, "approved")
    assert gate.authorize(first) == (False, "already_acted")

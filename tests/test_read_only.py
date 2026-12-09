import pytest

from research_gate import ActionGate, ActionKind, Evidence, Outcome, Proposal


def test_read_only_does_not_require_approval():
    proposal = Proposal(
        id="read-1",
        claim_id="c1",
        action=ActionKind.READ_ONLY,
        target="local-review",
        rationale="inspect evidence",
        evidence=(Evidence("source", 1.0, "observed"),),
    )
    gate = ActionGate()

    ok, reason = gate.authorize(proposal)

    assert ok
    assert reason == "read_only"
    assert gate.audit() == [("read-1", Outcome.READ_ONLY, "")]


@pytest.mark.parametrize("action", ["delete_account", "", None, [], {}, ["read_only"]])
def test_unknown_actions_do_not_inherit_read_only_permission(action):
    proposal = Proposal(
        id="unknown-1",
        claim_id="c1",
        action=action,
        target="account",
        rationale="input from an unvalidated caller",
    )
    gate = ActionGate()

    assert gate.authorize(proposal) == (False, "unsupported_action")
    assert gate.audit() == [("unknown-1", Outcome.REFUSED, "")]

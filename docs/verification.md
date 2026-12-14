# Verification

Run from the repository root with Python 3.10+ and `pytest` installed.

```bash
python -m pytest
PYTHONPATH=src python -m research_gate.demo
```

Windows PowerShell:

```powershell
python -m pytest
$env:PYTHONPATH = "src"
python -m research_gate.demo
```

The demo needs only the standard library. If the test dependency is missing, install it in your development environment with `python -m pip install pytest`.

The behavior suite covers the authorization boundary directly:

| Behavior | Test |
|---|---|
| evidence-free approval blocked | `test_approval_cannot_bypass_the_evidence_requirement` |
| read-only bypass | `test_read_only_does_not_require_approval` |
| unknown actions denied rather than treated as read-only | `test_unknown_actions_do_not_inherit_read_only_permission` |
| no approval | `test_an_unapproved_irreversible_action_is_refused` |
| changed proposal / digest mismatch | `test_editing_a_proposal_after_approval_invalidates_it` |
| expired approval | `test_an_expired_approval_is_refused` |
| replay / already acted | `test_an_action_cannot_be_replayed` |
| allowed once | `test_an_approved_action_proceeds` |
| named approver required | `test_an_approval_must_name_a_person` |

CircleCI additionally compiles `src/`, runs the walkthrough, and verifies that the public documentation and provenance files are present.

A checked-in CI configuration does not establish the result for a particular remote commit. Inspect that commit's checks before claiming a CI pass.

[The gate tests](../tests/test_research_gate.py) cover raw action strings, invalid lifetimes, non-finite clock readings, timestamps before the grant, the exact expiry boundary and replay.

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


## Concurrent redemption regression

Python 3.13.5, Linux, hash-matched source snapshot: all 28 original tests and 25 new regression cases passed (53 total). On the original main source, 24 of those 25 new cases failed. The race test forces two workers into the old check-before-consume window, and verifies exactly one authorization plus one already-acted denial after the fix. An additional local stress run performed 100 rounds of eight simultaneous attempts; each round allowed exactly one. The test suite uses only synthetic proposals. No real action, external service, or paid compute was used. This is not an independent reviewer or a remote CI result. The original walkthrough was not rerun in this change.


## Exact-effect regression (December 14, 2026)

On Linux / Python 3.13.5, the 53 original tests passed from the hash-matched parent revision. All 13 new cases failed before implementation (the new effect API was absent, and tied evidence sort keys were order-dependent). After the change all 66 tests passed. The tests check exact byte digests, empty and binary payloads, omitted and changed bytes, mutable-buffer rejection, legacy behavior, downgrade prevention, target changes, read-only handling, evidence summary tie-breaking, and concurrent requests. This is a local test run using synthetic data, not independent review or external transport acceptance. No original walkthrough was rerun. The existing proposal serialization format remains unchanged; the sort tie-breaker includes summary.

## Combined candidate verification (December 14, 2026)

Combined the exact-effect and atomic-redemption candidate with main at fd73334b1e4aacf19ea88e98269f77a0dd87bc10. Retained all current-main tests and strict action identity checks. Linux / Python 3.13.5: 92 tests passed. The source and test files were hash-checked against the candidate and current-main GitHub blobs. This is local verification, not remote CI or a separate reviewer.

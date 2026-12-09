# Human-Gated Research

You approve an agent's proposal to send a report to Alice. The agent changes the recipient to Bob but keeps the same green **Approved** badge.

That's not approval. That's a sticker.

This Python module binds approval to specific proposal fields: **claim ID, action, target, rationale, evidence, and proposal ID**. Change those reviewed fields and the old approval can't authorize the changed proposal.

## Try the gate locally

Requires **Python 3.10+**. The demo uses only the standard library; there are no runtime dependencies or credentials to configure.

```sh
git clone https://github.com/Niyam-Paneru/human-gated-research.git
cd human-gated-research
```

From the repository root, on Linux/macOS:

```sh
PYTHONPATH=src python -m research_gate.demo
```

Or Windows PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m research_gate.demo
```

The [demo](src/research_gate/demo.py) uses invented vendors and evidence. It authorizes local objects only; it does not visit targets or send anything. Expect these decisions, alongside the source-ranking example:

| Example | Result |
| --- | --- |
| Same ID, changed target | `proposal_changed_after_approval` |
| Never approved | `no_approval` |
| Exact approved proposal, first authorization | `approved` |
| Same authorization replayed | `already_acted` |
| Expired approval | `approval_expired` |
| Read-only research | `read_only` |

For tests, install `pytest` in your development environment and run `python -m pytest`. See [verification](docs/verification.md).

## What the gate checks

An approval applies to the reviewed version, not whatever the agent happens to have in its hands five minutes later. Swap the destination or evidence and the gate returns **proposal_changed_after_approval**.

| Situation | What the gate does |
| --- | --- |
| Missing required evidence | `propose()` and `approve()` reject it |
| Read-only research, no consequential action | Allow without write approval |
| Unknown action kind | Block with `unsupported_action` |
| No approval, expired approval, or used approval | Block the action |
| Proposal altered after review | Block; old content digest no longer matches |
| Exact approved proposal within its one-use window | Eligible for the approved action |

The digest covers the serialized proposal, not merely an approval ID. Authorization expires and is single-use: a successful `authorize()` consumes it **before** any external action takes place. Re-approving an already consumed proposal ID does not reset it.

And ten articles repeating the same source are still **one source group** — a photocopier is not an eyewitness. Group labels and evidence are supplied by the caller; this module does not investigate whether they are true or independent.

## The files behind the gate

[Proposal model](src/research_gate/proposal.py) · [digest](src/research_gate/digest.py) · [action gate](src/research_gate/gate.py) · [source grouping](src/research_gate/evidence.py) · [tests and verification](docs/verification.md).

## A very important limitation

Approvals are **in memory** and `approved_by` is a supplied name, **not authenticated identity**. There is no durable approval store or atomic coordination across workers. There's no mail transport, browser, production authorization service, or payment integration here.

The digest includes `claim_id`, not the separately stored `Claim.statement`, and the proposal has no separate email-body or attachment field. An application must bind the actual outbound payload to the reviewed proposal too; this module cannot detect edits to data it never receives. [Security notes](SECURITY.md) · [provenance](PROVENANCE.md).

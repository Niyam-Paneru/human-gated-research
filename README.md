# Human-Gated Research

You approved sending a report to Alice. Someone changed the recipient to Bob. Should the old approval still work?

This Python library binds a one-use approval to the proposal that was reviewed. Changing the target, rationale, evidence, action, claim ID or proposal ID changes what is being authorized.

## Try the gate locally

With Git and Python 3.10+, run the local example. It uses only the standard library.

```sh
git clone https://github.com/Niyam-Paneru/human-gated-research.git
cd human-gated-research/src
python -m research_gate.demo
```

| Change in the demo | Decision |
| --- | --- |
| Keep the ID and swap the target | `proposal_changed_after_approval` |
| Authorize the matching proposal once | `approved` |
| Present the same approval again | `already_acted` |
| Wait until the approval expires | `approval_expired` |

The [example](src/research_gate/demo.py) also groups sources. Five articles that repeat the same wire story still have one eyewitness.

## Integration details

A successful authorization consumes the approval before any external action. The caller supplies reviewer identity and source groups. The digest covers the recorded proposal fields, including the claim ID. To protect an email body or attachment, your app must bind that payload to the review as well.

Approvals live in memory. The demo operates on local objects and sends nothing. [Approval gate](src/research_gate/gate.py) · [Digest](src/research_gate/digest.py) · [Test cases](docs/verification.md) · [Scope](SECURITY.md)

# Human-Gated Research — local guide

[Back to the project](README.md)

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

Use an `ActionKind` member. A raw string such as `"read_only"` is rejected. Supply a trusted clock and a positive, finite lifetime. The gate accepts an unused matching approval at its exact time limit and refuses it after that instant.

Approvals live in memory. The demo operates on local objects and sends nothing. [Approval gate](src/research_gate/gate.py) · [Digest](src/research_gate/digest.py) · [Test cases](docs/verification.md) · [Scope](SECURITY.md)

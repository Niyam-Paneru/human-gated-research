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


### Concurrent callers and timing

Approval issuance, authorization and audit snapshots are serialized within one `ActionGate` instance. Checking and consuming a one-use approval is a single critical section. Only explicit supported `ActionKind` members are accepted. The default clock is monotonic; `Approval.granted_at` therefore represents clock-relative time, not an epoch timestamp. An injected clock must be trusted, finite, non-reentrant, and non-decreasing across its observed samples. The gate rejects rollback, invalid TTLs and invalid clock values. As before, an approval is valid at the exact TTL boundary and expires after it.

This is single-process, in-memory protection. Do not share mutable internal state across instances or change configuration concurrently. A process restart or a second gate does not share the consumption history. The caller must authenticate the reviewer, bind all externally applied bytes and durably reconcile actual external effects before retrying. No external action is performed by the gate.

This change carries forward the strict action and timing checks from the older `fix/deny-unknown-actions-and-invalid-clocks-20261011` branch onto the current main base, and adds serialization and rollback protection. See [Python monotonic time](https://docs.python.org/3/library/time.html#time.monotonic) and [lock objects](https://docs.python.org/3/library/threading.html#lock-objects).


### Bind an exact outgoing effect

For a new integration, pass the immutable bytes reviewed by the approver to `gate.approve(proposal, "operator", effect=body)` and the exact same bytes to `gate.authorize(proposal, effect=body)`. The additional SHA-256 digest binds those bytes alongside the existing proposal digest. A changed or omitted body is denied without consuming the matching approval. Empty bytes are distinct from no binding. Mutable buffers and text strings are not accepted as effect bytes. A bound approval cannot be downgraded to a metadata-only approval under the same proposal ID. Read-only actions cannot use this effect path.

For an email or HTTP request the caller must construct the exact reviewed operation envelope, including all relevant destination, content, attachment and parameter bytes, and transmit exactly what was authorized. Binding only an email body does not protect its other fields. Legacy calls without `effect` remain metadata-only for compatibility; they are not approval for unreviewed bytes. The gate does not perform transport, authenticate the reviewer, or persist consumption across processes.

# Failure modes

## Proposal changes after approval
The target, rationale, or evidence changes while the id stays the same. Response: digest mismatch blocks the action.

## Approval expires
Circumstances may have changed. Response: require fresh approval.

## Irreversible action is replayed
An already-used approval appears again. Response: refuse the duplicate action.

## Evidence has weak independence
Many citations trace back to the same source group. Response: count independent groups, not raw link count.

## Read-only work gets over-gated
A harmless local inspection would require the same ceremony as an external action. Response: keep read-only work outside the irreversible gate.

## Unknown action is mistaken for read-only work
A new or misspelled action is absent from the irreversible set. Response: only the explicit read-only action bypasses approval; unsupported actions are denied.

## Proposal has no evidence
The system tries to approve unsupported reasoning. Response: `propose()` and `approve()` reject evidence-free proposals. Constructing the dataclass alone does not perform that check.

## The authorization clock predates the grant

If the current time predates approval, the gate refuses the action. Both times must be finite and the lifetime must be finite and positive. The caller is responsible for providing a trusted clock.

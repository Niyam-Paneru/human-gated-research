# Invariants

1. **Irreversible actions require human approval.**
2. **Approval binds to the exact proposal digest.**
3. **Changed proposal content invalidates old approval.**
4. **Approval expires.**
5. **An approval cannot authorize the same irreversible action twice.**
6. **Read-only work stays outside the expensive approval path.**
7. **Evidence ranking uses independent corroboration, not raw citation count.**
8. **Only `ActionKind.READ_ONLY` bypasses approval.** A string alone never qualifies.
9. **Approval times must be finite.** The lifetime must be positive and authorization cannot predate the grant.

10. **Observed approval clocks never go backward.** An observed expired grant cannot revive through rollback.
11. **One-use consumption is serialized within a gate instance.** This is not restart or cross-process durability.
12. **A byte-bound grant requires the identical effect bytes.** A missing or changed effect is denied; callers must still enforce the approved envelope at transport.

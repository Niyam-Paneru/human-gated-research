# Invariants

1. **Irreversible actions require human approval.**
2. **Approval binds to the exact proposal digest.**
3. **Changed proposal content invalidates old approval.**
4. **Approval expires.**
5. **An approval cannot authorize the same irreversible action twice.**
6. **Read-only work stays outside the expensive approval path.**
7. **Evidence ranking uses independent corroboration, not raw citation count.**

8. **Only explicit, supported action enum members are accepted.** Unknown actions cannot inherit read-only permission.
9. **Observed approval clocks never go backward.** Invalid timing fails closed; an observed expired approval cannot revive through a clock rollback.
10. **One-use approval consumption is serialized within a gate instance.** This does not establish cross-process or restart durability.

The human approves a proposal, not an identifier.

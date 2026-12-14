# Human-Gated Research

You approved sending the report to Alice. Someone changed the recipient to Bob. Bob seems lovely. He still wasn’t on the approval.

This Python library ties a one-use approval to the research proposal a reviewer actually saw. Change the target or the evidence and the proposal needs another review.

**[Try swapping the recipient](RUN.md#try-the-gate-locally)** · [Read the one-use approval gate](src/research_gate/gate.py)

The local example also tries a matching approval twice and checks what happens after it expires. Every proposal stays on your machine.

A clock can break the deal, too. If the current time comes before the approval was granted, [the gate refuses the request](tests/test_research_gate.py).

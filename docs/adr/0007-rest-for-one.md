# 7. Rest-for-one

**Decision.** `Strategy.RestForOne`: a crash of child `n` restarts `n` and every running child with a higher number. Lower ones keep their state.

**Why.** Children are numbered in start order, and shutdown already lets later children depend on earlier ones to the end (ADR 4). Restarts had no answer to that: one-for-one leaves dependants with state built on something that is gone, and one-for-all throws away earlier state that the crash cannot have touched.

**How.** The group-wide epoch became one mark per child. A crash marks the children it concerns, and a child clears its mark when it rebuilds. A flag is enough, and it keeps the model small: with counters it took 15 times as long. All else is as in one-for-all, with the same promise: such a child rebuilds before it handles anything sent after the crash.

**Not in sequence.** Later children do not wait for the crashed child's backoff or `init`. An `init` that asks an earlier child waits in that child's mailbox, so give that `ask` a deadline longer than the backoff. Waiting in sequence would need a "ready" state per child, and a dependant whose dependency is slow would stop serving.

**Order is the only dependency.** A child that depends on nothing but has a high number restarts too. Put independent children first, or in a group of their own.

**Checked by** the model of ADR 4, which now keeps its own account of who must restart. It finds both missing and needless restarts, with a broken variant for each.

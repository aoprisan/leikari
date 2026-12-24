# 13. Restart on request

**Decision.** `Group.restart(child)` makes a child start over without a crash, and with it whoever the strategy would restart had it crashed.

**Why.** Fresh state is sometimes wanted for a reason the actor cannot know: a configuration changed, a device was swapped. Without this, a program would need a message in every actor that returns `Crash`, which spends the restart limit, waits for the backoff and fills the crash log with things that are not faults.

**The strategy applies.** Siblings that depend on the child's state depend on it whatever the reason for a restart.

**Same promise as after a crash.** What is sent after `restart` has returned meets rebuilt state. The running handler finishes on the old one. That also means it does not free a stuck handler: nothing can (ADR 12).

**One level at a time.** A child is named by its number in the group at hand. To restart one deep in a tree, use the inner group that `body` was given, or restart the whole branch.

**How.** It sets the marks that a crash sets for siblings (ADR 7), so branches and pools follow without code of their own. A child that is waiting out a backoff still does so, and then starts once.

**Checked by** the group model, with two more broken variants: a request that spares the siblings and one that counts as a crash.

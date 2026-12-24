# 14. Ending one child

**Decision.** `Group.stop(child)` ends one child after the message in hand. The others go on, whatever the strategy.

**Why.** A program that loses a device wants its actor gone and the rest untouched. Closing the mailbox works through everything queued first, and a nested group has no mailbox to close.

**The strategy does not apply.** It says what a failure means for others. This is no failure, and a child that ends by itself does not disturb its siblings either (ADR 4). Whether later children depend on this one is for the caller to know.

**Out of turn on purpose.** A shutdown goes in reverse order, and a stopped child waits for nobody. Once a shutdown has begun, `stop` does nothing and says so, or it would break that order.

**It wins over restarts.** A stopped child that crashes, waits out a backoff or is asked to restart ends all the same.

**`Shutdown`, not an `Exit` of its own.** What it means for the caller is the same: ended from outside, unread mail left behind.

**Not done.** The number stays used, so a child cannot be started again under it. A group that has to add children later needs spare numbers.

**How.** One more mark in the `Roster`. Branches and pools ask it whether they may leave, as in a shutdown, so they needed no code of their own.

**Checked by** the group model with single stops for up to two children (three without), and the nested model with a stop of the branch. Three broken variants are caught: a stop that ends everybody, a stopped child that is restarted, and a branch that does not hear of it.

# 1. The caller owns mailbox and timers

**Decision.** `run` borrows its mailbox, and `run_timed` also borrows `Timers`. Neither closes or drains them. (`Pool` owns its mailboxes and returns unread mail from `finish`.)

**Why.** If `run` owned the mailbox, unread messages would have to be dropped or returned with `Exit`. Dropping is not possible for linear messages such as an `ask`, and returning them would put the message type into every `Exit`. With a borrow, senders and the actor share the channel for the length of a scope, and what is left stays where it was.

**Consequences.**
- The caller releases the mailbox: `Channel.release`, or `close_drain` when messages are linear.
- An actor that stops leaves its mailbox open, so senders on a bounded mailbox can block until the scope ends. Close it when the actor returns if that matters.
- Pending timers and queued messages survive a restart. A periodic timer must be set again before anything that can crash.
- `Exit.Cancelled` is separate from `Exit.Closed`: only the first may leave the job half done.

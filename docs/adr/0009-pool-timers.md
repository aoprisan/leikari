# 9. Timers in a pool

**Decision.** `Pool.send_after(to, delay, msg)` delivers a message to a pool actor later. The pool keeps all timers, and the workers fire them between turns.

- **Not through the mailbox.** A due message goes into a second queue of the actor, without a limit. Through the mailbox, a full one would hold timers up or reorder them. The two queues take turns, also from one turn to the next, so neither starves the other.
- **`close` does not wait for timers.** Otherwise an actor that always sets the next one would keep its pool open for good. What never fired is in `Report.unfired`, soonest first.
- **No cancel**, for the same reason as in `Timers`: a number in the message does it.
- **Accuracy.** Never early. Up to about 5 ms late, because a waiting worker is not woken when a timer is set. It looks up by itself, as it does for backoff.

**How.** One worker at a time takes the agenda, a heap, out of a channel of capacity 1. An atomic holds the time of the next timer, so a worker with nothing to fire reads one number. The worker resets that number *before* it collects newly set timers, and a setter lowers it *after* handing its timer in. In any other order a timer can be forgotten.

**Cost.** No measurable change per message for actors without timers. That needed a counter beside the second queue: asking the queue itself on every message made a lone actor half as slow again or worse.

**Also changed.** `run_timed` uses the same heap. It kept a sorted list, which is quadratic when many timers are pending.

**Checked by** a model of the notice protocol with two broken variants (the protocol, not the code), seed-swept tests, and a stress test on real threads that fails if the reset comes too late or the last look at the second queue is missing.

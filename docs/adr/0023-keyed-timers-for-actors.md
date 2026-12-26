# 23. Keyed timers for actors

**Decision.** Actors use a `TimerDriver` as it is: it sends to their mailbox. There is no new call for it, only rules, a lesson and tests.

**The rules.**
- The actor keeps the number of its last arming for each key and ignores a message with another. The library cannot do this, as the message is of the actor's own type.
- `init` arms or cancels every key. A crash loses the numbers but not the timers. As a key has only one timer, arming it again leaves none behind, and what the old one sent during the backoff is told by its number.
- The driver is closed after the actor has ended. In the other order the actor goes on, but gets `.None` and no timeouts.

**Not done.**
- *The driver clears its timers at a restart.* It would have to know of actors, and the timers of others with it.
- *(Done since, ADR 24.) A `run_keyed` with the timers in the actor's own loop.* It would save the thread and could not be refused by a full mailbox. `Timers` with a number does that today for a few timers. Worth another look if somebody has many actors with many timers each.
- *One driver for several actors.* It has one destination. The caller can send on from there.

**What step 4 asked for besides** exists since milestone 6: messages to self (`Timers.after`), an idle call (`run_timed`) and backoff with jitter (`Policy`).

**`pkg/schedule` was looked at and not taken.** It is written in Blood and needs only `Clock`, and it has exponential backoff with a cap and jitter. But `Policy.delay` is a few lines, is pure already, and counts crashes in a row, while the limit counts them in a window. Its schedules are built by calls that can fail, so a `Policy` could no longer be a plain value with defaults.

**Checked by** tests in virtual time for a stale message, a crash during a repeating timer, a restart on request, a group shutdown and a driver that ends first. In a random run of readings and crashes, a watch must go off after every silence and at no other time. On real threads, no alarm may come early. Three planted mistakes were caught, among them an actor that does not compare the numbers.

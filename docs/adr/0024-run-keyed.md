# 24. `run_keyed`: timers by key in the actor's own loop

**Decision.** `run_keyed` is `run` with `OwnTimers`. The library makes them and passes them to `init` and `receive`. They use no thread and never go through the mailbox.

**Why besides a `TimerDriver`.** The loop does everything the handler asked for before it looks for a timer that is due. So a timer that was cancelled or replaced never arrives, not even if it was due already. With a driver such a message may wait in the mailbox, and the actor has to compare numbers. A full mailbox cannot refuse a timer either.

**Timers belong to the state.** A restart discards them, and `init` arms new ones. This is unlike `Timers` and the mailbox, which survive (ADR 1). Those are the caller's. A timer by key is part of what the actor was doing, and without numbers a new state could not tell an old one. The loop therefore keeps state and timers in one value, and takes a timer out only when it hands it over. If it were taken out while waiting, a sibling's crash at that moment would rebuild the state, and hand it the timer of the old one.

**Not done.**
- *An idle call.* A key that is armed again with every message does that.
- *`cancel` says whether there was a timer.* The handler only leaves a request, as a closure for the wait and one for the handler may not both change the timers.
- *Other tasks may arm.* That needs a driver.

**Checked by** exact tests in virtual time, a watch over random readings and crashes, and two children in a group where one crashes at random while the other's timer is due. These ran over 200 seeds, and two tests run on real threads. Three planted mistakes were caught: requests that are not carried out, a timer that starves the mailbox, and one that fires early. A trap planted where a timer is found gone after a rebuild showed that the group test does get there.

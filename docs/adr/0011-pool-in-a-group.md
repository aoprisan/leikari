# 11. A pool as a child of a group

**Decision.** `Group.run_pool` gives a whole pool one seat in a group and runs its workers on threads of its own. Restarts and shutdown reach the pool's actors with the promises that plain children have.

**Restart.** A sibling's crash may ask the seat to start over. The pool then raises its *generation*, and an actor whose state is from an older one builds new state before it handles its next message. So 10,000 actors do not all rebuild at once, and those without mail never do.

**Several workers, one seat.** Only one worker is told of a restart. It raises the generation while it still holds the group's lock. Each worker takes that lock with a message in hand before it reads the generation, so none can handle something new on old state. One flag per worker would not do: each would raise the generation, and an actor could lose state that it had just built.

**Shutdown** ends the workers and leaves the pool open, just as it leaves mailboxes alone. What was not handled is in the reports. To have it handled, close the pool first.

**A pool actor that gives up is no crash of the seat.** One bad actor among thousands should not restart the rest, and its mailbox is closed for good, so a restart could not bring it back. It is in the crash log.

**The pool outlives a restart of its branch**, as mailboxes do. It counts up a generation whenever it is started, so state from before does not carry over.

**Checked by** a model of how several workers learn of a restart (the protocol, not the code), with both mistakes named above as broken variants, by seed-swept tests with one to three workers and by tests on real threads.

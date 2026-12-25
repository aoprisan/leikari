# 19. A program to show

**Decision.** `examples/sandpile.blood` runs a sandpile in which every cell is a pool actor.

**Why this one.** The final picture of a sandpile does not depend on the order in which its cells topple (Dhar, 1990). So the picture is a check: whatever the threads do, it must be the one that a plain loop draws. A demo that only looks busy proves nothing. It also needs messages between neighbours on full mailboxes, which is where a pool is most likely to go wrong.

**Full mailboxes.** Mailboxes hold four messages. A handler must not wait for room, or cells that wait for each other would stop the pool. So a cell remembers what it owes, adds what comes later, and tries again after a timer. `lossy` leaves that out, and the picture is wrong.

**When is it over?** `Pool.close` refuses new messages, so the program has to know that nothing moves any more. It counts messages and timers before it sends them and after it has handled them. At zero it closes the pool.

**What it does not show.** Supervision. Nothing in it can really fail, and a staged crash would be worse than none. `examples/device.blood` is about that.

**Rejected.** A supervisor for processes, whose crashes would be real. Blood 0.0.22 can only run a child and wait for it, so it would mostly be shell scripts. A chat server, which would need clients.

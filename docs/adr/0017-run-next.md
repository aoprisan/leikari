# 17. What a handler sends to runs next

**Decision.** Each worker of a `Pool` has a seat for one actor. When a handler sends to an actor that is not in line yet, that actor takes the seat and runs next on the same thread. Whoever sat there goes into the shared line. A sender outside the pool uses the line, as before.

**Why.** Putting an actor in line wakes a sleeping thread, and that costs far more than handling a message. One message on its way round a ring took about 3200 ns per hop with 4 workers, but 320 to 470 ns with one. Most of it was waking.

**Nobody waits for good.**

- **A slow handler** holds up the actor in its seat. A worker that finds nothing to do for 5 ms looks at all seats, and one that is always busy does so every 32 turns.
- **Two actors that keep sending to each other** would shut out the line. So every 16 turns the line goes first.
- A worker that leaves puts its actor in line.

**How a worker is recognised.** By `std.tasks.job_id()`, looked up among 16 seats. Workers beyond that go without. Code that a handler forks is another job and uses the line.

**The price.** If a handler sends first and then computes for a while, the other actor starts up to 5 ms later than before, although a worker was idle. Waking one each time is just what this avoids. A handler that has much to do should send last.

**Rejected.** Letting workers spin before they sleep made one sender to many actors 2 to 6 times faster, and the ring nearly twice as slow. A fiber runtime: 0.0.22 has nothing to build it on.

**Result.** 340 to 580 ns per hop for up to 200 actors. A backlog costs the same as before, and so does a single outside sender, whose time still goes into waking threads. ADR 18 is about that one.

**Checked by** a model of the protocol (not the code) with three broken variants, seed-swept tests of the three points above, and a stress test on real threads with more workers than seats.

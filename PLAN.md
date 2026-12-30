# Plan

Milestones 1 to 24 are done.

1. **Harden the seed.** Review the API. Add tests for scope cancellation, a full mailbox, an `ask` that times out, and a late answer. Make `ask`'s timeout cover the send as well, or explain in an ADR why not.
2. **Model the restart logic.** A `verify` model of crash, restart, give up and clock movement. Invariants: never more than `max_restarts` in a window, and `GaveUp` is final. Add a deliberately broken variant that the model must catch.
3. **Groups.** Supervise several children: one-for-one, then one-for-all. Define shutdown order, and what happens to each mailbox on restart.
4. **Deterministic tests.** Run actors on `Tasks.Deterministic` with `SimClock` under `blood test --engine vm`. Replay a failing schedule from its seed.
5. **Many actors, few threads.** A fixed set of workers that runs ready mailboxes, with a message budget per turn. Benchmark against one thread per actor and publish both results.
6. **Timers and backoff.** Exponential backoff with jitter from `Random`, a delayed message to self, and an idle timeout.
7. **Release.** README with a runnable example (a supervised device connection that reconnects), limits stated first, tag `v0.1.0`. `v0.2.0` is for Blood 0.0.26, `v0.2.1` for 0.0.27 and `v0.2.2` for 0.0.28.
8. **Rest-for-one.** A third group strategy: a crash restarts the child and those after it, which may depend on it, and leaves earlier ones alone.
9. **Nested groups.** A whole group as one child of another. Giving up climbs the tree, restarts and shutdown go down it.
10. **Pool timers.** Delayed messages for pool actors, without a cost for actors that use none.
11. **Asking a pool.** `Pool.ask`, with the deadline and the outcomes of `ask`.
12. **Crash log.** Who crashed, when, why and what followed, for groups, trees of groups and pools.
13. **Pools in a group.** A whole pool as one child: restarts and shutdown reach its actors.
14. **Stuck actors.** Who has been in a handler for how long, in a whole tree.
15. **Restart on request.** Fresh state for a child, and those that depend on it, without a crash.
16. **Ending one child.** While the rest of the group goes on.
17. **Starting a child again.** A new child may take the number of one that has ended.
18. **Single pool actors.** Restart or stop one, and revive one that gave up.
19. **Run next.** An actor that a pool handler sends to runs next on the same thread, without waking another one.
20. **One at a time.** The workers of a pool are woken one after the other, as long as there is work for them.
21. **A showcase.** `examples/sandpile.blood`: thousands of pool actors draw a picture that shows whether a message was lost.
22. **Blood 0.0.23.** Message types are bounded by `std.Storable` too, which the new compiler asks for.
23. **Keyed timers.** One task serves many timers and sends a message to a channel when one is due: `after`, `every` and `cancel` by key. Free of actor types.
    1. **Spike.** Done. A task in `recv_timeout` wakes for an earlier timer and for a deadline, on threads and on the VM.
    2. **Pure core.** Done: `keyed_timers.blood`, ADR 20.
    3. **Driver.** Done: `timer_driver.blood`, ADR 21.
    4. **Actor use.** Done: `actor_timers_tests.blood`, tutorial 9, ADR 23. Messages to self, idle calls and backoff existed already (milestone 6).
    5. **Example and benchmark.** Done: `examples/connection.blood`, with a response timeout, a keepalive and backoff. `examples/timer_bench.blood`, with 10, 1,000 and 100,000 armed timers. The numbers are in the README.
24. **Durations.** Done: `std.time.Duration` in all public calls, before the first release (ADR 22).
25. **Timers by key in the actor's own loop.** Done: `run_keyed` and `Group.run_keyed`, ADR 24. A cancelled timer never arrives, and a full mailbox keeps none out.
26. **Fit for daily use.** Done: sanitizers in CI, `just deep` every night with new input, a changelog.

Out of scope: clustering, remote actors, persistence, hot reload, cron.

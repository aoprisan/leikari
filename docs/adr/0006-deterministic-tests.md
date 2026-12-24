# 6. Schedule tests run on VM fibers

**Decision.** Tests tagged `vm` provide `Tasks.Deterministic` and `SimClock`, take `(seed: u64)` and pass it to `std.tasks.fiber_seed`. `blood test` picks the VM for them by itself. `just seeds N` widens the sweep, and a failure prints the command that replays it.

**Why.** One seed is one interleaving, and time is virtual, so tests can state exact times.

**Limits.**
- Fibers switch only where they wait. A race between two instructions, such as the pool's hand-over, never shows; that needs a model and a stress test on real threads.
- `std.tasks.scope_cancelled` is always false on the VM, so cancelling a backoff is tested on real threads.
- The same tasks without the VM run inline, where an actor that waits for its mailbox can hang, so these tests must not be forced to `--engine native`.

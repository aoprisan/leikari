# Plan

Done in the seed: `run`, `Policy`, `Restarts`, `Exit`, `ask`, `answer`, with 7 tests.

1. **Harden the seed.** Review the API. Add tests for scope cancellation, a full mailbox, an `ask` that times out, and a late answer. Make `ask`'s timeout cover the send as well, or explain in an ADR why not.
2. **Model the restart logic.** A `verify` model of crash, restart, give up and clock movement. Invariants: never more than `max_restarts` in a window, and `GaveUp` is final. Add a deliberately broken variant that the model must catch.
3. **Groups.** Supervise several children: one-for-one, then one-for-all. Define shutdown order, and what happens to each mailbox on restart.
4. **Deterministic tests.** Run actors on `Tasks.Deterministic` with `SimClock` under `blood test --engine vm`. Replay a failing schedule from its seed.
5. **Many actors, few threads.** A fixed set of workers that runs ready mailboxes, with a message budget per turn. Benchmark against one thread per actor and publish both results.
6. **Timers and backoff.** Exponential backoff with jitter from `Random`, a delayed message to self, and an idle timeout.
7. **Release.** README with a runnable example (a supervised device connection that reconnects), limits stated first, tag `v0.1.0`.

Out of scope: clustering, remote actors, persistence, hot reload.

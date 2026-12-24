# 2. `ask` has one deadline for room and reply

**Decision.** `timeout_ns` covers the wait for room in a full mailbox and the wait for the reply together. No room in time is `Full { msg }`; a closed mailbox or cancelled scope is `Undelivered { msg }`; no reply in time is `Timeout`.

**Why.** A caller sets a timeout to bound how long it is stuck. In the seed a full mailbox could hold it forever. `Full` is separate because it is safe to send again, while `Timeout` is not.

**How.** `Channel` has no send with a timeout in Blood 0.0.22, so `ask` tries, pauses (20 µs, doubling to 1 ms) and tries again. The pause is a `recv_timeout` on a private channel, which also ends on cancellation.

**Consequences.**
- There is no fairness: a plain blocked `send` can take a freed slot first.
- Time is read from `std.sync.wait_clock_ns`, the clock `recv_timeout` uses, so `ask` needs no `Clock` and works on virtual time.
- The library never sends a request twice.
- `Pool.ask` is the same code with `Pool.try_send` in place of the mailbox. The pool sees every attempt, so a request counts as open work only once it is accepted.

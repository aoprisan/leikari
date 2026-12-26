# 22. Lengths of time are `Duration`

**Decision.** Every public call and field that takes or gives a length of time uses `std.time.Duration`, and has lost its `_ns`: `ask(mailbox, std.time.seconds(1), ..)`, `Policy { backoff: std.time.millis(20) }`. This comes before `v0.1.0`, as it breaks every caller.

**Why.** A bare `u64` does not say its unit. Programs had an `MS` constant each, and a forgotten one was a wait of 50 ns that compiled.

**What stays a number.**
- **Points in time**: `now`, `Crash.at_ns`, `Fired.due`. They are what `std.sys.Clock.now` gives.
- **`KeyedTimers`**, the pure core. It adds lengths to `now`, up to `u64.MAX`, and `Duration` reaches only half as far.
- **Everything inside.** `durations.blood` converts at the edge.

**Negative lengths** count as 0, so a delay that is overdue is due at once. Failing would add a case to every call for something that rarely matters. The period of `TimerDriver.every` must be longer than 0, by contract.

**sponn** ([spoon](https://github.com/aoprisan/spoon)) reads the nanoseconds, because std plans to make that field private. It needs no capabilities and defines no type of its own, so nobody who uses leikari has to know it. Its constructors fail on overflow and cannot be used while a channel is alive, so the examples use those of `std.time`, which trap instead.

**Consequence.** The longest wait is 292 years instead of 584.

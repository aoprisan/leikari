<!-- program: examples/tutorial/testing_tests.blood -->
# 10. Testing

Actors run at the same time, so a test can pass a hundred times and then fail. Blood can run the same program on a simulated scheduler and clock instead, where a *seed* decides who goes next. A failure then happens again every time you use its seed.

```mermaid
flowchart LR
    S[Seed] --> D[Deterministic scheduler<br>simulated clock]
    P[Your actors, unchanged] --> D
    D --> R[Same seed, same run]
```

## The set-up

```blood
@tag("vm")
test "a crash loses the total, and the backoff is on the simulated clock" (seed: u64) {
    std.tasks.fiber_seed(seed)
    provide { std.tasks.Tasks.Deterministic, std.tasks.SimClock } {
```

The actors are the same as in the program. Only what is `provide`d differs.

## Waiting costs nothing

The actor in this test waits a whole minute before its restart. The clock simply jumps ahead:

```blood
        // A whole minute of backoff, in no time at all.
        assert std.sys.Clock.now() - from == 60000 * MS
        assert exit == .Closed { restarts: 1 }
```

## Many schedules

```sh
blood test -k "a crash loses the total" --tag vm --seeds 0:200
```

If one fails, Blood prints a `--replay` command that runs exactly that schedule again.

## On real threads

The simulated scheduler switches only at certain points, so keep a few tests with `std.tasks.PoolTasks` and `std.sys.Clock.Live` too. In those, **wait for an event, not for a time**: a sleep of 20 ms is plenty here and too short on a busy machine. Lesson 5 waits like this:

```blood examples/tutorial/groups.blood
        while g.next_crash() is .None { std.sys.Clock.sleep(std.time.millis(1)) }
```

## Where to go from here

- [`examples/device.blood`](../../examples/device.blood) puts timers, a group, `ask` and backoff together.
- [`examples/connection.blood`](../../examples/connection.blood) uses timers by key for timeouts, and [its test](../../examples/connection_tests.blood) checks every time exactly.
- The [reference](../reference.md) lists every call and the usual mistakes.
- The [design decisions](../adr) say why things are as they are.

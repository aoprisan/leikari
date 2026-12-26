<!-- program: examples/tutorial/crashes.blood -->
# 2. Crashes and restarts

When a handler cannot go on, it returns `Crash`. The actor throws its state away, builds a new one and goes on with the next message.

```mermaid
stateDiagram-v2
    [*] --> Running: build state
    Running --> Running: Continue
    Running --> Waiting: Crash, restart allowed
    Waiting --> Running: build fresh state
    Running --> GaveUp: Crash, one too many
    Running --> Stopped: Stop
    GaveUp --> [*]
    Stopped --> [*]
```

**Only `Step.Crash` is supervised.** A trap (an index out of bounds, an overflow, a failed `assert`) ends the whole process, and no supervisor can help. Check what can go wrong and return `Crash`.

## The policy

```blood
    let policy: leikari.Policy = .{ max_restarts: 2, window: std.time.seconds(5), backoff: std.time.millis(20), max_backoff: std.time.seconds(1) }
```

| Field | Meaning | Default |
|---|---|---|
| `max_restarts` | How many restarts are allowed within the window | 3 |
| `window` | The window, which slides along | 5 s |
| `backoff` | The wait before the first restart. It doubles with each crash in a row | 0 |
| `max_backoff` | Where the doubling ends. 0 means that every wait is the same | 0 |
| `jitter_seed` | Spreads the waits, so that actors that crashed together do not come back together. Get one with `policy.jittered()` | none |

After a whole window without a crash, the wait starts small again.

> Make the window longer than the waits. With a wait of 10 s and a window of 5 s the window is never full, and the actor never gives up.

## What happens

The mailbox holds `Add(5)`, `Boom`, `Add(1)`, `Boom`, `Boom`, `Add(7)`.

```sh
blood run leikari_examples.tutorial.crashes.main
```

```text
fresh state
total: 5
crash
fresh state
total: 1
crash
fresh state
crash
ended: Exit.GaveUp { restarts: 2, reason: boom }
unread: [Msg.Add { 0: 7 }]
```

- After the first crash the total is 1, not 6: the state is new.
- **The message that crashed is gone.** It is not tried again, or it would just crash the actor again.
- The other messages survive. `Add(1)` was queued during the crash and is handled after it.
- The third crash is one more than the policy allows, so the actor gives up.

**Try it:** set `max_restarts` to 3. What changes in the last two lines?

Next: [3. Asking](3-asking.md)

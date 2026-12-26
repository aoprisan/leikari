<!-- program: examples/tutorial/timers.blood -->
# 4. Timers and idle calls

`leikari.run_timed` is `run` for an actor that cares about time. It adds two things: messages the actor sends itself for later, and a call when nothing has happened for a while.

```mermaid
flowchart LR
    M[(Mailbox)] --> N{Next}
    T[(Timers)] -- when due --> N
    N -- message --> H[Handler]
    N -- nothing for idle_after --> I[Idle call]
    H -- timers.after --> T
```

## A tick that sets itself again

```blood
                    { (mut ticks: u64, move _m: Msg) -> leikari.Step =>
                        ticks = ticks + 1
                        say("tick $ticks")
                        if ticks < 3 { timers.after(std.time.millis(20), .Tick) }
                        leikari.Step.Continue
                    },
```

The first tick is set before the actor starts, with `timers.after(std.time.nanos(0), .Tick)`.

## Nothing to do

```blood
                    { (mut ticks: u64) -> leikari.Step =>
                        say("quiet after $ticks ticks")
                        leikari.Step.Stop
                    })
```

This runs after 200 ms without a message or a timer, because the program passes `.Some(std.time.millis(200))`. With `.None` it never runs.

## What happens

```sh
blood run leikari_examples.tutorial.timers.main
```

```text
tick 1
tick 2
tick 3
quiet after 3 ticks
ended: Exit.Stopped { restarts: 0 }
timers left: 0
```

- A timer never fires early. It fires between two messages, so a slow handler makes it late.
- **Timers survive a crash**, like messages do. Set the next tick *first* in the handler: if the handler crashes before that, the ticking ends. [`device.blood`](../../examples/device.blood) shows this.
- There is no cancel. Put a number into the message and ignore those that are out of date. Or use timers by key, see [lesson 9](9-watchdog.md).
- Like the mailbox, `Timers` belongs to you. What never fired is in `Timers.into_vec`.

Next: [5. Groups](5-groups.md)

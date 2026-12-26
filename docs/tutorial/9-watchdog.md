<!-- program: examples/tutorial/watchdog.blood -->
# 9. Timers by key

Some timers are set again and again and hardly ever fire: "no reading for 200 ms", "no answer within a second". `leikari.TimerDriver` gives every timer a key. Setting a key again replaces its timer, and `cancel` forgets it. A task of its own waits for the times and sends a message to the actor's mailbox.

```mermaid
flowchart LR
    A[Actor] -- "after, every, cancel" --> D[TimerDriver]
    D -- when due --> M[(Mailbox)]
    M --> A
    D -- mailbox full --> R[(refused)]
```

## Setting it

```blood
fn watch(timers: leikari.TimerDriver<str, ()>) -> Option<u64> needs { std.sys.Clock } {
    timers.after("silence", std.time.millis(200), ())
}
```

The result is the *number* of this arming. The actor keeps the last one as its state:

```blood
                .Reading(n) => {
                    say("reading $n")
                    armed = watch(timers)
                },
```

## A message that comes too late

While the actor is busy, its timer can fire. The message then waits in the mailbox, behind a reading that would have stopped it. Nobody can take it back, so compare the numbers:

```blood
                .Silence { generation } => {
                    if armed == .Some(generation) { return leikari.Step.Crash { reason: "silence" } }
                    say("an old timer, ignored")
                },
```

## After a crash

The driver knows nothing of the crash, so its timers go on. But the new state does not know their numbers. So **arm every key in `init`**, or cancel it. That replaces what the actor left behind:

```blood
        { =>
            say("watching")
            watch(timers)
        },
```

## Putting it together

The driver gets a `fork`, and turns what fires into the actor's kind of message:

```blood
                timers.run(mailbox, refused, { (move f: leikari.Fired<str, ()>) -> Msg => Msg.Silence { generation: f.generation } })
```

End it after the actor. Without `close` the scope would wait for it for ever.

```blood
            say("ended: ${std.tasks.Task.join_ok(move actor)}")
            // The driver last: until then the actor may need it.
            timers.close()
```

## What happens

```sh
blood run leikari_examples.tutorial.watchdog.main
```

```text
watching
reading 1
a long report
reading 2
an old timer, ignored
watching
ended: Exit.GaveUp { restarts: 1, reason: silence }
driver: TimerEnd.Closed, still armed: 0
```

The report takes 600 ms, so the timer of reading 1 fires in the middle of it. After reading 2 it really is silent: the actor crashes, starts over, hears nothing again, and gives up.

- **A full mailbox refuses timers too.** The message goes to `refused`, and the actor never hears of it. Give the mailbox room, and look into `refused`.
- This is not real-time. Do not use it as a safety function.

## Which timers?

| | `Timers` ([lesson 4](4-timers.md)) | `TimerDriver` |
|---|---|---|
| Threads | None of its own | One for each driver |
| Goes through the mailbox | No, so it cannot be refused | Yes |
| Replace, cancel, repeat | By hand, with a number in the message | By key |
| Who may set one | Only the actor | Any task |

For one or two timers take `Timers`. Take a `TimerDriver` for many timers that mostly do not fire, or if others set them. A driver has one destination, so each actor needs its own. In a [`Pool`](7-pools.md) use `Pool.send_after`.

Next: [10. Testing](10-testing.md)

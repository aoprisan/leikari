<!-- program: examples/tutorial/pools.blood -->
# 7. Pools

`run` and `Group` give every actor a thread. That is good for dozens. A `Pool` runs thousands of actors of one kind on a few threads.

```mermaid
flowchart LR
    S[Senders] --> A1[(actor 0)] & A2[(actor 1)] & A3[(...)] & A4[(actor 999)]
    A1 & A2 & A4 -- has mail --> L[Line]
    L --> W1[Worker] & W2[Worker] & W3[Worker] & W4[Worker]
```

An actor with mail stands in line. A worker takes it, handles a few of its messages and puts it back at the end if it has more. One worker at a time runs an actor, so its state still needs no locks.

## The program

```blood
        // 1000 actors, room for 8 messages each, at most 16 messages per turn.
        let pool = leikari.Pool.new<u64, Msg>(1000, 8, 16, .{ max_restarts: 0 })
```

A worker is one `Pool.work` call in a `fork`. The handler gets the actor's number:

```blood
                    pool.work({ (_actor: u64) -> u64 => 0u64 }, { (_actor: u64, mut n: u64, move m: Msg) -> leikari.Step =>
```

You send to a number instead of a mailbox:

```blood
            for actor in 0u64..1000 { for k in 0u64..3 { let _ = pool.send(actor, .Add(k)) } }
```

## Single actors

Each actor has its own restart history. One that gives up ends alone. `restart` brings it back, and `stop` ends one:

```blood
            let _ = pool.restart(7)
            say("actor 7 takes mail: ${pool.try_send(7, .Add(1)) is .Ok(_)}")

            // Actor 8 is not needed any more.
            let _ = pool.stop(8)
            say("actor 8 takes mail: ${pool.try_send(8, .Add(1)) is .Ok(_)}")
```

`pool.close()` lets the workers finish what is queued and go home. `Pool.finish` then reports on every actor: how it ended, and what it never handled.

```sh
blood run leikari_examples.tutorial.pools.main
```

```text
actor [7]: Verdict.GaveUp
actor 7 takes mail: true
actor 8 takes mail: false
7: Exit.Closed { restarts: 0 }
9: Exit.Closed { restarts: 0 }
handled or returned: 3001 of 3001
```

## Pool or threads?

| | `run`, `Group` | `Pool` |
|---|---|---|
| Actors | Dozens | Thousands |
| Kinds of actor | Any mix | One kind per pool |
| A handler that blocks | Holds up itself only | **Holds a worker.** As many of them as workers stop the whole pool |
| Timers | `run_timed` | `Pool.send_after`, up to about 5 ms late |

A pool is for many actors, and for actors that mostly send to each other. The README has the numbers.

An actor that a handler sends to runs next on the same worker, once the handler is done. If a handler has much to do, let it send last.

> Never call `Pool.send` or `Pool.ask` from a handler of the same pool: the workers could all be waiting for each other. Use `Pool.try_send`.

`Pool.ask` works like `leikari.ask`. A pool can also be one child of a group, with `Group.run_pool`.

Next: [8. Watching and steering](8-watching.md)

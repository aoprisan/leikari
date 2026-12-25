# leikari

Supervised actors for Blood, on its scoped tasks and channels.

**Experimental.** Blood is early pre-alpha, and so is this package. Do not use it to control real equipment.

The name: Icelandic for "actor" or "player".

## Limits

- **Traps are not supervised.** A trap (overflow, index out of bounds, a failed `assert`) aborts the whole process and skips `defer`. Supervision covers `Step.Crash` and scope cancellation, nothing else.
- **`run` and `Group` use one OS thread per actor, and one more per nested group or pool.** Plan for dozens. Blood 0.0.22 allows 254 threads on a 4-CPU machine and gives each an 8 MiB stack. `Pool` runs many actors on few threads.
- **A handler that never returns cannot be ended.** It is not restarted, and a shutdown waits for it. `Group.busy` shows it.
- **The message that crashes an actor is gone.** It is not redelivered.
- **A timed-out `ask` has an unknown outcome.** The actor may still act on it. Only `Full` and `Undelivered` mean that it never saw the request.
- **Everything ends with its scope.** There is no global actor system, no detached actor, no actor registry, no clustering and no persistence.
- **A group child reacts to a restart or shutdown within about 5 ms** while it waits, and not before its handler returns while it works.
- **Timers in a `Pool` can be about 5 ms late**, and later while all workers are busy. They are never early.
- **A blocked handler in a `Pool` holds a worker.** Enough of them stop the pool.
- **An actor in a `Pool` can start about 5 ms late** if the handler that sent to it goes on working. Send last.

## Learn it

- [Tutorial](docs/README.md#tutorial): nine short lessons, each with a program you can run
- [Visual guide](docs/visual/index.html): crash actors in the browser and see what the others do (download the file and open it)
- [Reference](docs/reference.md): every public call, and the usual mistakes

## A first actor

```blood
let mailbox = std.sync.Channel.new<Msg>(16)
let exit = scope {
    let actor = fork {
        leikari.run(mailbox, .{ max_restarts: 3 }, { => Counter { n: 0 } }, { (mut s: Counter, move m: Msg) -> leikari.Step =>
            match m {
                .Add(k) => { s.n = s.n + k; leikari.Step.Continue },
                .Boom => leikari.Step.Crash { reason: "boom" },
                .Quit => leikari.Step.Stop,
            }
        })
    }
    let _ = mailbox.send(.Add(1))
    std.sync.Channel.close(mailbox)
    std.tasks.Task.join_ok(move actor)
}
let unread = std.sync.Channel.into_vec(move mailbox)
```

## What there is

| | |
|---|---|
| `run` | One actor: its state, one mailbox, one message at a time, restarts after a crash |
| `run_timed`, `Timers` | The same with messages to self after a delay, and an idle call |
| `ask`, `Pool.ask`, `answer` | Request and reply with one deadline. Forgetting to answer does not compile |
| `Policy` | Restarts allowed per window, exponential backoff, a cap, optional jitter |
| `Group` | Several children under one restart limit: one-for-one, one-for-all or rest-for-one, shutdown in reverse order |
| `Group.run_group` | A whole group as one child of another: a supervision tree |
| `Group.run_pool` | A whole pool as one child of a group |
| `Pool` | Many actors of one kind on a fixed number of threads, with timers (`send_after`) |
| `Group.restart` | Fresh state for a child on request, without a crash |
| `Group.stop` | Ends one child while the others go on. A new one can take its number later |
| `Pool.restart`, `Pool.stop` | The same for one pool actor. A restart also revives one that has ended |
| `Group.busy` | Who has been in a handler for how long, to find stuck actors in a tree |
| `Group.next_crash`, `Pool.next_crash` | Who crashed, when, why and what followed: the latest 256, for a whole tree of groups |

The caller owns mailboxes and timers and gets back whatever was not handled.

## Example: a device connection that reconnects

[`examples/device.blood`](examples/device.blood) polls a pretend device on a timer. When the connection drops, only the device actor restarts, waits longer each time, and connects again.

```sh
just setup     # install Blood 0.0.22
just example
```

```text
device: connected
device: read 21
device: read 22
device: read 23
device: connection lost, starting over
device: connected
...
store: Exit.Shutdown { restarts: 0 }
device: Exit.Shutdown { restarts: 3 }, with 1 poll not fired
```

## One thread each, or a pool?

`just bench`, nanoseconds per message, median of five runs, on a 4-CPU cloud VM (Xeon, 2.1 GHz, Linux). The handlers do almost nothing, so this is overhead only. Expect other numbers elsewhere.

| load | actors | one thread each | pool of 4 workers |
|---|---:|---:|---:|
| backlog | 1 | 56 | 133 |
| backlog | 8 | 22 | 49 |
| backlog | 64 | 17 | 46 |
| backlog | 200 | 24 | 50 |
| backlog | 10000 | does not fit | 66 |
| spread | 1 | 93 | 771 |
| spread | 8 | 8102 | 7280 |
| spread | 64 | 8174 | 6910 |
| spread | 200 | 7493 | 6563 |
| spread | 10000 | does not fit | 1295 |
| ring | 2 | 860 | 338 |
| ring | 8 | 15196 | 360 |
| ring | 64 | 17524 | 478 |
| ring | 200 | 17156 | 583 |
| ring | 10000 | does not fit | 1020 |

- **backlog**: everything is queued up front. The pool costs about twice as much per message (a little more with one actor).
- **spread**: one sender, actors that keep falling asleep. Both spend their time waking threads. These numbers can differ by a factor of two from run to run.
- **ring**: one message goes from actor to actor. The pool is about 30 times faster from 8 actors on: an actor that a handler sends to runs next on the same thread, so no other has to be woken.

So the pool is for many actors, and for actors that mostly send to each other. Use `run` for a few that are busy by themselves.

## Development

```sh
just ci          # check and test
just docs        # the tutorial's code and output against the real programs
just seeds 500   # every schedule test under 500 interleavings
```

`PLAN.md` has the milestones, `docs/adr` the design decisions, and `CLAUDE.md` what we learned about the compiler.

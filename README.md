# leikari

Supervised actors for Blood, on its scoped tasks and channels.

**Experimental.** Blood is early pre-alpha, and so is this package. Do not use it to control real equipment.

The name: Icelandic for "actor" or "player".

## Status

Version 0.1, for Blood 0.0.26 only. Within the limits below it is meant to be complete and to stay up, and this is what is checked:

- **On every push:** all tests on x86 and ARM, those with a simulated scheduler under 200 orders of events, the races on real threads several times,
  and the address and thread sanitizers.
- **Every night:** the property tests and the simulated scheduler with seeds that nobody has tried.

What we cannot give is a stable compiler underneath. How the version numbers work is in the [changelog](CHANGELOG.md).

## Limits

- **Traps are not supervised.** A trap (overflow, index out of bounds, a failed `assert`) aborts the whole process and skips `defer`. Supervision covers `Step.Crash` and scope cancellation, nothing else.
- **`run` and `Group` use one OS thread per actor, and one more per nested group or pool.** Plan for dozens. Blood 0.0.23 allows 254 threads on a 4-CPU machine and gives each an 8 MiB stack. `Pool` runs many actors on few threads.
- **A handler that never returns cannot be ended.** It is not restarted, and a shutdown waits for it. `Group.busy` shows it.
- **The message that crashes an actor is gone.** It is not redelivered.
- **A timed-out `ask` has an unknown outcome.** The actor may still act on it. Only `Full` and `Undelivered` mean that it never saw the request.
- **Everything ends with its scope.** There is no global actor system, no detached actor, no actor registry, no clustering and no persistence.
- **A group child reacts to a restart or shutdown within about 5 ms** while it waits, and not before its handler returns while it works.
- **This is not real-time.** Every timer is best effort: never early, but it can be late by any amount. Do not use one for a safety function or to control real equipment.
- **Timers in a `Pool` can be about 5 ms late**, and later while all workers are busy. They are never early.
- **A blocked handler in a `Pool` holds a worker.** Enough of them stop the pool.
- **An actor in a `Pool` can start about 5 ms late** if the handler that sent to it goes on working. Send last.

## Use it

With Blood 0.0.26, in your project. No release supports it yet: v0.1.0 needs 0.0.25 or older, so this takes a commit.

```sh
blood pkg add https://github.com/aoprisan/leikari.git --name=leikari --rev=0802ae4b5a5cc574a9839717ba6a353f5ea5ba29 --caps Clock,Random,Scheduler
```

It brings [sponn](https://github.com/aoprisan/sponn) along, a small package for durations that needs no capabilities. `--caps` lists what leikari may use: the clock, random numbers for jitter, and threads. Blood refuses to add it without them.

## Learn it

- [Tutorial](docs/README.md#tutorial): ten short lessons, each with a program you can run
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
| `run_keyed`, `OwnTimers` | The same with timers by key, once or repeated, in the actor's own loop. A cancelled one never arrives |
| `TimerDriver` | One task that serves many timers by key, once or repeated, and sends a message when one is due |
| `KeyedTimers` | The same without the task, for a loop of your own |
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

## Try it: a sandpile of actors

![Sand spreads from the middle and leaves a pattern](docs/sandpile.gif)

```sh
just sandpile          # as large as your terminal allows
just sandpile 101      # 10201 actors, for a window of 101 columns and 54 rows
just sandpile lossy    # what happens if a full mailbox is ignored
```

Every cell is an actor in a `Pool` on four threads. A cell with four grains or more topples and sends sand to its neighbours. The order in which they topple makes no difference to the final picture, so it must be the one that a plain loop draws, and a single lost message would show. The program checks that. Ours handled 18 million messages in 12 seconds for 10201 actors, and found a mailbox full 3.5 million times.

The plain loop does this without any actors, of course. The point is that thousands of them agree with it. Nothing crashes here: for supervision, see the next example. The program is [`examples/sandpile.blood`](examples/sandpile.blood).

## Example: a device connection that reconnects

[`examples/device.blood`](examples/device.blood) polls a pretend device on a timer. When the connection drops, only the device actor restarts, waits longer each time, and connects again.

```sh
just setup     # install Blood 0.0.26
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

## Example: noticing that the other side is gone

[`examples/connection.blood`](examples/connection.blood) uses a `TimerDriver`. After 100 ms of silence the link asks for a sign of life. If no answer comes within 50 ms, it crashes, waits a little longer each time, and connects anew. The device is pretend.

```sh
just connection
```

```text
201 ms: quiet, are you there?
251 ms: no answer
279 ms: connecting
329 ms: no answer
400 ms: connecting
400 ms: connected
400 ms: reading 23
```

[A test](examples/connection_tests.blood) runs the same program on a simulated clock and compares every time exactly.

## What do many timers cost?

`just timer-bench`, on a 4-CPU cloud VM (Xeon, 2.3 GHz, Linux). Nanoseconds for each timer, median of five runs. `KeyedTimers` is the core alone, `TimerDriver` includes the way to its thread and back.

| | armed | arm | arm again | cancel | fire |
|---|---:|---:|---:|---:|---:|
| `KeyedTimers` | 10 | 36 | 23 | 23 | 33 |
| `KeyedTimers` | 1,000 | 33 | 23 | 24 | 70 |
| `KeyedTimers` | 100,000 | 66 | 56 | 49 | 216 |
| `TimerDriver` | 10 | 2322 | 2322 | 2307 | 18080 |
| `TimerDriver` | 1,000 | 207 | 212 | 131 | 923 |
| `TimerDriver` | 100,000 | 294 | 357 | 376 | 985 |

How late 1,000 further timers were, 1 ms apart, in microseconds:

| armed | median | 99% within | worst | threads |
|---:|---:|---:|---:|---:|
| 10 | 155 | 294 | 1011 | 3 |
| 1,000 | 156 | 285 | 330 | 3 |
| 100,000 | 178 | 306 | 353 | 3 |

- With 10 timers most of the time goes into waking threads, shared by only 10. These rows differ by a factor of two or more from run to run.
- **Timers that are due together come one after the other**, about 1 µs apart. So the last of 100,000 is about 0.1 s late.
- The number of armed timers hardly changes how late one is. The worst case is up to the operating system: another run had 2.9 ms.
- The process has 1 thread before any driver runs and 3 with one, however many timers there are.

## One thread each, or a pool?

`just bench`, nanoseconds per message, median of five runs, on a 4-CPU cloud VM (Xeon, 2.1 GHz, Linux). The handlers do almost nothing, so this is overhead only. Expect other numbers elsewhere.

| load | actors | one thread each | pool of 4 workers |
|---|---:|---:|---:|
| backlog | 1 | 51 | 152 |
| backlog | 8 | 21 | 52 |
| backlog | 64 | 23 | 44 |
| backlog | 200 | 25 | 48 |
| backlog | 10000 | does not fit | 64 |
| spread | 1 | 87 | 749 |
| spread | 8 | 7725 | 1698 |
| spread | 64 | 7526 | 2094 |
| spread | 200 | 7444 | 3060 |
| spread | 10000 | does not fit | 2082 |
| ring | 2 | 519 | 329 |
| ring | 8 | 13425 | 333 |
| ring | 64 | 14174 | 389 |
| ring | 200 | 14770 | 475 |
| ring | 10000 | does not fit | 1016 |

- **backlog**: everything is queued up front. The pool costs about twice as much per message (a little more with one actor).
- **spread**: one sender, actors that keep falling asleep. Most of the time goes into waking threads. The pool wakes one worker at a time, which makes it about 2 to 4 times faster from 8 actors on. These numbers can differ by a factor of two from run to run.
- **ring**: one message goes from actor to actor. The pool is about 30 times faster from 8 actors on: an actor that a handler sends to runs next on the same thread, so no other has to be woken.

So the pool is for many actors, and for actors that mostly send to each other. Use `run` for a few that are busy by themselves.

## Development

```sh
just ci          # check and test
just connection  # the connection with timeouts
just timer-bench # what many timers cost
just docs        # the tutorial's code and output against the real programs
just seeds 500   # every schedule test under 500 interleavings
```

`PLAN.md` has the milestones, `docs/adr` the design decisions, and `CLAUDE.md` what we learned about the compiler.

## Licence

[MIT](LICENSE)

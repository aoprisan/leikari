<!-- program: examples/tutorial/first.blood -->
# 1. A first actor

An actor owns some state and a mailbox. It takes one message at a time, so nothing else ever touches the state and you need no locks.

```mermaid
flowchart LR
    S[Senders] -- send --> M[(Mailbox)]
    M -- one at a time --> H[Handler]
    H <--> T[(State)]
    H -- Continue --> M
    H -- Stop --> E[Exit]
```

## The messages and the state

```blood
enum Msg { Add(u64), Quit }

struct Counter { total: u64 }
```

## The actor

`leikari.run` needs a mailbox, a restart policy (`.{}` is the default, see lesson 2), a function that builds the state, and a handler. The handler says what comes next: a `Step`.

```blood
    leikari.run(mailbox, .{}, { => Counter { total: 0 } }, { (mut c: Counter, move m: Msg) -> leikari.Step =>
        match m {
            .Add(k) => {
                c.total = c.total + k
                say("total: ${c.total}")
                leikari.Step.Continue
            },
            .Quit => leikari.Step.Stop,
        }
    })
```

`run` blocks until the actor ends. To do something else meanwhile, call it in a `fork`, inside a `scope`:

```blood
        let mailbox = std.sync.Channel.new<Msg>(16)
        let exit = scope {
            let actor = fork { count(mailbox) }
            for m in [Msg.Add(1), .Add(2), .Add(3), .Quit, .Add(9)] { let _ = mailbox.send(m) }
            std.tasks.Task.join_ok(move actor)
        }
        let unread = std.sync.Channel.into_vec(move mailbox)
```

## What happens

```sh
blood run leikari_examples.tutorial.first.main
```

```text
total: 1
total: 3
total: 6
ended: Exit.Stopped { restarts: 0 }
unread: [Msg.Add { 0: 9 }]
```

- The last `Add(9)` came after `Quit`. It is not lost: **the mailbox is yours**, not the actor's, and unread messages stay in it.
- The mailbox has room for 16 messages. `send` waits when it is full, which slows a fast sender down. `try_send` never waits.
- The scope does not end before the actor has. There are no actors in the background.

## Three ways to end

| | |
|---|---|
| The handler returns `Stop` | At once. Unread mail stays in the mailbox |
| You close the mailbox | After everything in it has been handled |
| The scope is cancelled | A message that is already queued may still be handled |

`run` returns an `Exit` that tells which it was.

**Try it:** remove `.Quit` from the list and close the mailbox after the loop with `std.sync.Channel.close(mailbox)`. What does `ended` say now, and what is unread?

Next: [2. Crashes and restarts](2-crashes.md)

<!-- program: examples/tutorial/asking.blood -->
# 3. Asking

`send` tells an actor something. `leikari.ask` also waits for an answer.

```mermaid
sequenceDiagram
    participant C as Caller
    participant A as Actor
    C->>A: Get, with a reply handle
    Note over C: waits, up to the deadline
    A->>C: answer(handle, 23)
```

## The question carries the way back

The message holds a `Sink`, a handle that takes one answer:

```blood
    Get { to: std.sync.Sink<u64> },
```

The actor answers it with `leikari.answer`. The handle is *linear*: it must be used. **A handler that forgets to answer does not compile.**

```blood
            .Get { to } => leikari.answer(move to, target),
```

If the actor cannot answer, it has to say so by releasing the handle:

```blood
            .Bad { to } => {
                // The handle has to go somewhere, or this does not compile.
                std.sync.Sink.release(move to)
                return leikari.Step.Crash { reason: "bad question" }
            },
```

## The caller

`ask` puts the handle into the message for you. The deadline covers everything: waiting for room in the mailbox, and then for the answer.

```blood
            let got = leikari.ask(mailbox, std.time.seconds(1), { (move to: std.sync.Sink<u64>) -> Msg => Msg.Get { to: move to } })
```

## Four ways to get no answer

```sh
blood run leikari_examples.tutorial.asking.main
```

```text
get:  answer 23
bad:  no reply: it will never come
slow: timeout: it may still have been handled
late: undelivered: the actor never saw it
```

| Error | Did the actor see it? | Safe to ask again? |
|---|---|---|
| `Full` | No, there was no room until the deadline | Yes |
| `Undelivered` | No, the mailbox is closed | Yes, elsewhere |
| `NoReply` | It dropped the question, for example in a crash | Only if handling it twice does no harm |
| `Timeout` | **Unknown.** It may be handling it right now | Only if handling it twice does no harm |

`Full` and `Undelivered` give you the message back, because there is an unused handle in it.

> Two actors that ask each other wait for each other until the deadline. Let one side `send` instead.

Next: [4. Timers](4-timers.md)

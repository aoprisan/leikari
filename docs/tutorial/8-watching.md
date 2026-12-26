<!-- program: examples/tutorial/watching.blood -->
# 8. Watching and steering

A running group can tell you two things, and take three orders.

```mermaid
flowchart LR
    G[Group] -- next_crash --> C[Who crashed, and why]
    G -- busy --> B[Who is at work, for how long]
    Y[You] -- restart --> G
    Y -- stop --> G
    Y -- shutdown --> G
```

## Stuck actors

A handler that never returns is not a crash. Nothing restarts it, and a shutdown waits for it. A thread cannot be ended safely from outside, so all the group can do is tell you:

```blood
            while g.busy(std.time.millis(100)).is_empty() { nap(5) }
            for b in g.busy(std.time.millis(100)) { say("stuck: ${b.path}") }
```

What to do is up to you: raise an alarm, close the device the handler waits for, or end the process.

## Fresh state on request

After a change of configuration, say. The strategy applies as in a crash, but it does not count against the limit:

```blood
            say("restart: ${g.restart(0)}")
```

A running handler finishes first. So this does not free a stuck actor either.

## Ending one child

The others go on, whatever the strategy:

```blood
            say("stop: ${g.stop(0)}")
            say("old: ${std.tasks.Task.join_ok(move old)}")
```

Once it has ended, its number is free for a new one. Join the old one first: two at once trap.

```blood
            let new = fork { child(g, 0, mailbox, done) }
```

## What happens

```sh
blood run leikari_examples.tutorial.watching.main
```

```text
stuck: [0]
restart: true
stop: true
old: Exit.Shutdown { restarts: 1 }
new: Exit.Closed { restarts: 0 }
```

`next_crash` gives you the crashes one by one, oldest first. Lessons 5 to 7 use it. A group keeps the latest 256, and a gap in their `seq` numbers tells that you missed some.

**In a tree, ask the outermost group.** It knows about all the groups and pools in it. The inner ones know nothing.

Next: [9. Timers by key](9-watchdog.md)

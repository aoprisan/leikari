<!-- program: examples/tutorial/trees.blood -->
# 6. Trees of groups

A child of a group can be a whole group. That gives each part of a program its own strategy and its own limit, and a failure climbs only as far as it has to.

```mermaid
flowchart TB
    P[plant<br>OneForOne, 3 restarts] --> S[0: store]
    P --> L[1: line<br>OneForAll, 0 restarts]
    L --> SE[1,0: sensor]
    L --> MO[1,1: motor]
    SE -. crash .-> L
    L -. gives up .-> P
    P == starts it anew ==> L
```

## The branch

`run_group` takes a strategy, a policy, the number of children, and a function that starts them. It is called again for every restart, with a new group:

```blood
                plant.run_group(1, .OneForAll, .{ max_restarts: 0 }, 2, { (line: leikari.Group) -> () =>
                    let _ = starts.fetch_add(1, .SeqCst)
                    scope {
                        let s = fork { child(line, 0, sensor) }
                        let m = fork { child(line, 1, motor) }
                        let _ = std.tasks.Task.join_ok(move s)
                        let _ = std.tasks.Task.join_ok(move m)
                    }
                })
```

The mailboxes `sensor` and `motor` are made *outside* the function, so what is queued survives when the branch is started again.

## What happens

The sensor crashes twice:

```sh
blood run leikari_examples.tutorial.trees.main
```

```text
crash at [1, 0]: sensor lost, Verdict.GaveUp
crash at [1]: sensor lost, Verdict.Restarted { wait: Duration { ns: 0 } }
crash at [1, 0]: sensor lost, Verdict.GaveUp
crash at [1]: sensor lost, Verdict.Restarted { wait: Duration { ns: 0 } }
store: Exit.Shutdown { restarts: 0 }
line:  Exit.Shutdown { restarts: 2 }, started 3 times
```

- The line allows no restart, so its first crash ends it. **For the plant, a group that gives up is one crash** of child 1, and the plant's policy decides.
- The new line starts with a clean history.
- The store never noticed anything.
- The numbers in brackets are the path from the group you ask, here child 0 of child 1.

A restart or a shutdown from above goes down the whole tree, with the same promise as in one group.

Next: [7. Pools](7-pools.md)

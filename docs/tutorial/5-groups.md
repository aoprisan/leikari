<!-- program: examples/tutorial/groups.blood -->
# 5. Groups

Actors often depend on each other. A `Group` supervises several and decides what a crash of one means for the others.

## Three strategies

Child 1 crashes. The marked children start over:

```mermaid
flowchart TB
    subgraph one [OneForOne]
        direction LR
        A0[0] ~~~ A1[1 crashed]:::hit ~~~ A2[2]
    end
    subgraph all [OneForAll]
        direction LR
        B0[0]:::new ~~~ B1[1 crashed]:::hit ~~~ B2[2]:::new
    end
    subgraph rest [RestForOne]
        direction LR
        C0[0] ~~~ C1[1 crashed]:::hit ~~~ C2[2]:::new
    end
    one ~~~ all ~~~ rest
    classDef hit fill:#b3122f,color:#fff
    classDef new fill:#f2b632,color:#000
```

| Strategy | Use it when |
|---|---|
| `OneForOne` | the children do not care about each other |
| `OneForAll` | all of them share something that must be built together |
| `RestForOne` | each child depends on those before it |

Children are numbered in the order they depend on each other: 0 first.

## The program

Each child is one `Group.run` in a `fork`, with its number:

```blood
    g.run(number, mailbox, { => 0u64 }, { (mut n: u64, move m: Msg) -> leikari.Step =>
```

The policy belongs to the group. **All children share one restart limit.** The group is made for three children:

```blood
    let g = leikari.Group.new(strategy, .{}, 3)
```

Each child counts to 1, then child 1 crashes, and everybody is asked for their count:

```sh
blood run leikari_examples.tutorial.groups.main
```

```text
Strategy.OneForOne: [1, 1, 1], then [1, 0, 1]
Strategy.OneForAll: [1, 1, 1], then [0, 0, 0]
Strategy.RestForOne: [1, 1, 1], then [1, 0, 0]
```

**The promise:** what is sent after a crash never meets state from before it. A sibling that is in the middle of a message finishes that one on its old state, and starts over before the next.

## Shutdown goes backwards

`g.shutdown()` ends the children from the highest number down. Each keeps working until all those after it have ended, so nobody loses something it depends on:

```mermaid
sequenceDiagram
    participant G as Group
    participant C0 as Child 0
    participant C1 as Child 1
    participant C2 as Child 2
    G->>C2: end
    C2-->>G: Shutdown
    G->>C1: end
    C1-->>G: Shutdown
    G->>C0: end
    C0-->>G: Shutdown
```

Queued messages are not handled first. They stay in the mailboxes, which are yours. The same happens when the group gives up.

> A waiting child notices a restart or a shutdown within about 5 ms. A busy one notices when its handler returns.

Next: [6. Trees](6-trees.md)

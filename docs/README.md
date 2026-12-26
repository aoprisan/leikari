# leikari documentation

**Experimental.** Read the [limits](../README.md#limits) first.

- **[Visual guide](visual/index.html)**: crash actors in the browser and see what the others do. GitHub shows the source only: download the file and open it.
- **Tutorial**: ten short lessons. Each has a program you can run, and its code and output are checked in CI.
- **[Reference](reference.md)**: every public call, and the usual mistakes.
- **[Design decisions](adr)**: why things are as they are.

## Tutorial

| Lesson | You learn |
|---|---|
| [1. A first actor](tutorial/1-first-actor.md) | State, mailbox, `Step`, and who owns unread mail |
| [2. Crashes and restarts](tutorial/2-crashes.md) | `Crash`, `Policy`, backoff and giving up |
| [3. Asking](tutorial/3-asking.md) | Request and reply, and what each error means |
| [4. Timers](tutorial/4-timers.md) | Messages to self, and idle calls |
| [5. Groups](tutorial/5-groups.md) | Three strategies, and shutdown in reverse |
| [6. Trees](tutorial/6-trees.md) | Groups in groups, and how a failure climbs |
| [7. Pools](tutorial/7-pools.md) | Thousands of actors on a few threads |
| [8. Watching and steering](tutorial/8-watching.md) | Stuck actors, `restart` and `stop` |
| [9. Timers by key](tutorial/9-watchdog.md) | Timeouts that are set again and again, or cancelled |
| [10. Testing](tutorial/10-testing.md) | The same schedule every time |

You need Blood 0.0.23 (`just setup`). Run the programs from the top folder of the repository.

## What do I need?

```mermaid
flowchart TB
    A{How many actors?} -- one --> T{Does it need the time?}
    T -- no --> R[run]
    T -- yes --> RT[run_timed]
    A -- "a few that belong together" --> G[Group]
    A -- hundreds or more of one kind --> P[Pool]
    G -- parts with limits of their own --> RG[Group.run_group]
    P -- supervised with others --> RP[Group.run_pool]
```

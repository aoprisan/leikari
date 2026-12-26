# Reference

Lengths of time are `std.time.Duration`: `std.time.millis(50)`, `std.time.seconds(5)`. A negative one counts as 0. Points in time, such as `now` and `at_ns`, are readings of `std.sys.Clock.now` in nanoseconds.

The comments in the source say more: `blood show leikari.Group.run`, for example.

## One actor

| Call | What it does |
|---|---|
| `run(mailbox, policy, init, receive) -> Exit` | Runs an actor on the calling thread until it ends |
| `run_timed(mailbox, timers, policy, idle_after, init, receive, idle) -> Exit` | The same with timers, and `idle` after `idle_after` without anything to do (`.None`: never) |
| `run_keyed(mailbox, policy, init, receive, wrap) -> Exit` | `run` with `OwnTimers`, which `init` and `receive` get as an argument. `wrap` turns a `Fired` into the actor's kind of message |

`init` builds the state: `() -> S`. `receive` handles a message: `(mut S, move M) -> Step`. `idle` gets the state only.

**`Step`**, what a handler returns:

| | |
|---|---|
| `Continue` | On to the next message |
| `Stop` | The actor ends. It is not restarted |
| `Crash { reason }` | The state is thrown away. The policy decides about a restart |

**`Exit`**, why an actor ended. Each has `restarts`:

| | |
|---|---|
| `Stopped` | The handler returned `Stop` |
| `Closed` | The mailbox was closed and everything in it handled |
| `Cancelled` | The scope around it was cancelled |
| `GaveUp { reason }` | One crash more than the policy allows |
| `Shutdown` | Its group shut down, or `Group.stop` or `Pool.stop` ended it |

## Restarts

**`Policy`** has the fields `max_restarts` (3), `window` (5 s), `backoff` (0), `max_backoff` (0) and `jitter_seed` (none). Write only those you change: `.{ max_restarts: 5 }`.

| Call | What it does |
|---|---|
| `Policy.jittered(p) -> Policy` | The same policy with a random `jitter_seed`. Can fail |
| `Policy.delay(p, streak, draw) -> Duration` | The wait after `streak` earlier crashes in a row |

**`Restarts`** is the history that a policy is judged on. The actors keep their own. Use it to supervise something that is no actor:

| Call | What it does |
|---|---|
| `Restarts.new()` | An empty history |
| `Restarts.allow(r, policy, now) -> bool` | Notes a crash and says whether a restart is allowed |
| `Restarts.crash(r, policy, now) -> Option<Duration>` | The same with the wait before the restart. `.None`: give up |
| `Restarts.total(r) -> u64` | How many restarts were allowed so far |

## Asking

| Call | What it does |
|---|---|
| `ask(mailbox, timeout, make) -> Result<R, AskError<M>>` | Sends the message `make` builds around the reply handle, and waits for the answer |
| `answer(to, value)` | Answers, and uses the handle up |

**`AskError`**: `Full { msg }` and `Undelivered { msg }` mean that the actor never saw the question. `NoReply` means that the handle was released. `Timeout` means that the outcome is unknown.

## Timers

| Call | What it does |
|---|---|
| `Timers.new()` | Makes timers for one `run_timed` actor |
| `Timers.after(t, delay, msg)` | Sends the actor `msg` after the delay. Only that actor should call it |
| `Timers.into_vec(t) -> Vec<M>` | What never fired, soonest first |

**`OwnTimers`** are timers by key in the loop of one [`run_keyed`](#actors) actor. What is cancelled or replaced never arrives, so there are no numbers to compare. They belong to the state: every start begins without any, so arm them in `init`.

| Call | What it does |
|---|---|
| `OwnTimers.after(t, key, delay, msg)` | Arms `key` once, and replaces its timer if it has one |
| `OwnTimers.every(t, key, period, repeat, msg)` | The same, again and again. The period must be longer than 0 |
| `OwnTimers.cancel(t, key)` | Forgets the timer, if there is one |

**`TimerDriver`** serves many timers by key on one thread. When one is due, it sends a message to a channel, such as an actor's mailbox. Any task may arm and cancel.

| Call | What it does |
|---|---|
| `TimerDriver.new(orders)` | No timers. Up to `orders` requests may wait for the driver |
| `TimerDriver.run(t, destination, refused, wrap) -> TimerReport` | Serves the timers. Call it once, in a `fork`. `wrap` turns a `Fired` into the destination's kind of message |
| `TimerDriver.after(t, key, delay, msg) -> Option<u64>` | Arms `key` once, and replaces its timer if it has one. Gives the generation, or `.None` if the driver has ended |
| `TimerDriver.every(t, key, period, repeat, msg) -> Option<u64>` | The same, again and again. The period must be longer than 0 |
| `TimerDriver.cancel(t, key) -> bool` | Forgets the timer, if there is one. `false` if the driver has ended |
| `TimerDriver.close(t)` | Ends the driver. What is still armed does not fire |
| `TimerDriver.release(t)` | Frees it afterwards |

The driver never waits for the destination. A message for which there is no room goes to `refused`, a channel of yours. Read it: a timer that repeats goes on filling it.

**`TimerReport`** has `end`, `pending` (how many timers were still armed) and `left` (messages for which `refused` had no room either). **`TimerEnd`** is `Closed`, `Cancelled` or `NoDestination` (the destination was closed).

**`Repeat`**: `FixedRate` stays on its grid. `FixedDelay` counts from when the last message was sent, not from when it was handled.

**`Fired`** has `key`, `generation`, `due`, `missed` and `msg`. `missed` counts the ticks of a fixed rate that were left out. With `OwnTimers` the generation is always 0 and says nothing. With the others, **a message may already be queued when its timer is cancelled or replaced**, so compare `generation` with that of your last arming.

**`KeyedTimers`** is the same without the task, for a loop of your own. It has no clock: you say what time it is, and take the messages out. Its lengths of time are nanoseconds too, as they are added to `now`.

| Call | What it does |
|---|---|
| `KeyedTimers.new()` | No timers. Keys need `Eq` and `Hash`, messages are plain values |
| `KeyedTimers.after(t, now, key, delay_ns, msg) -> u64` | Arms `key` once, and replaces its timer if it has one. Gives the generation |
| `KeyedTimers.every(t, now, key, period_ns, repeat, msg) -> u64` | The same, again and again. The period must not be 0 |
| `KeyedTimers.cancel(t, key) -> bool` | Forgets the timer. `false` if there was none |
| `KeyedTimers.next_due(t) -> Option<u64>` | When to look again |
| `KeyedTimers.pop_due(t, now) -> Option<Fired<K, M>>` | One timer that is due. Call it until it gives `.None` |
| `KeyedTimers.len(t) -> u64` | How many keys are armed |

## Groups

| Call | What it does |
|---|---|
| `Group.new(strategy, policy, children)` | A group with children numbered from 0 |
| `Group.run(g, child, mailbox, init, receive)` | `run` as a child |
| `Group.run_timed(g, child, mailbox, timers, idle_after, init, receive, idle)` | `run_timed` as a child |
| `Group.run_keyed(g, child, mailbox, init, receive, wrap)` | `run_keyed` as a child |
| `Group.run_group(g, child, strategy, policy, children, body)` | A whole group as a child. `body` starts its children, and is called again for each restart |
| `Group.run_pool(g, child, pool, workers, init, receive)` | A whole pool as a child, on `workers` threads |
| `Group.shutdown(g)` | Ends all children, last one first. Returns at once |
| `Group.restart(g, child) -> bool` | Fresh state for a child, and for those the strategy names |
| `Group.stop(g, child) -> bool` | Ends one child alone |
| `Group.busy(g, at_least) -> Vec<Busy>` | Who has been at work for that long, longest first |
| `Group.next_crash(g) -> Option<Crash>` | The oldest crash nobody has looked at |
| `Group.release(g)` | Ends the group once all children have ended |

**`Strategy`**: `OneForOne`, `OneForAll` or `RestForOne`.

**`Busy`** has `path` and `busy_for`. **`Crash`** has `seq`, `path`, `at_ns`, `reason` and `verdict`. **`Verdict`** is `Restarted { wait }`, `GaveUp` or `Ended` (it was about to end anyway).

`restart` and `stop` return `false`, and do nothing, if the child is not running or the group is shutting down. `restart` also does if the child was stopped.

## Pools

| Call | What it does |
|---|---|
| `Pool.new(actors, capacity, budget, policy)` | Actors numbered from 0, each with room for `capacity` messages, and at most `budget` of them per turn |
| `Pool.work(p, init, receive)` | Makes the calling thread a worker. Both functions also get the actor's number |
| `Pool.send(p, to, msg)` | Sends, and waits for room |
| `Pool.try_send(p, to, msg)` | Sends without waiting. This one is safe in a handler |
| `Pool.ask(p, to, timeout, make)` | `ask` for a pool actor |
| `Pool.send_after(p, to, delay, msg)` | Sends after a delay |
| `Pool.restart(p, actor) -> bool` | Fresh state for one actor, also if it has ended. `false` if the pool is closing |
| `Pool.stop(p, actor) -> bool` | Ends one actor. `false` if it has ended or was stopped |
| `Pool.next_crash(p) -> Option<Crash>` | As for groups. In a group, ask the group instead |
| `Pool.close(p)` | No more messages. The workers finish what is queued and return |
| `Pool.finish(p) -> Vec<Report>` | Ends the pool once its workers have returned |

**`Report`** has `exit`, `left` (unread messages) and `unfired` (from `send_after`).

## Usual mistakes

| Mistake | What happens | Instead |
|---|---|---|
| Expecting a failed `assert` or an overflow to restart the actor | The process ends | Check first, and return `Crash` |
| Sending the message that crashed again and again | The actor gives up | Fix the cause. The message is gone on purpose |
| Asking again after a `Timeout` | Something may happen twice | Ask again only if that does no harm |
| `Pool.send` or `Pool.ask` in a handler of the same pool | All workers may wait for each other | `Pool.try_send` |
| Waiting in a pool handler | Each holds a worker | Return, and go on when a message comes: `Pool.send_after`, or a reply. If it has to block, give it a thread: `run` or `Group` |
| Sending first in a long pool handler | The other actor may start about 5 ms late | Send last |
| Setting the next timer at the end of the handler | A crash ends the ticking | Set it first |
| A window shorter than the longest backoff | The actor never gives up | Make the window longer |
| Making mailboxes inside `run_group`'s `body` | Queued mail does not outlive a restart | Make them outside |
| Starting a child under a number that is still in use | A trap | Join the old one first |
| Asking an inner group for crashes or `busy` | It has none | Ask the outermost group |
| Acting on every `Fired` | A timer that was cancelled or replaced seems to fire | Compare its `generation` with the last one |
| Not arming in `init` | After a crash an old timer goes on, and the new state ignores it | Arm or cancel every key in `init` |
| Closing the `TimerDriver` before its actor has ended | `after` gives `.None`, and no timeout comes | Join the actor, then `close` |
| Cancelling one task while an actor beside it is to go on | The actor ends as `Cancelled`, as `Task.cancel` cancels the whole scope. The simulated scheduler does not show it | Join the actors first, then cancel what never ends by itself |
| Never reading `refused` | Memory grows while a timer repeats and its destination is full | Read it, or use `every` only where somebody listens |
| Two actors that `ask` each other | Both wait until the deadline | Let one side `send` |

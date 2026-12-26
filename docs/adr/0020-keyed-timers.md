# 20. Keyed timers: the core

**Decision.** `KeyedTimers<K, M>` holds at most one timer for each key: `after`, `every`, `cancel`, and `pop_due(now)`, which gives one due timer at a time. It is a value with no clock, task or channel in it, and knows nothing of actors, so that it can become a package of its own. A driver that sends the messages comes next.

**Why.** A sleeping task holds a thread, so thousands of device timeouts need one place that keeps them all. `Timers` belongs to a single actor and cannot cancel.

**How.** A key has a slot, a slot has a deadline in `std.sys.TimerHeap`, and slots are used again.

- **Generations.** Cancelling cannot call back a message that is already in a queue. So each arming has a number, `Fired` carries it, and the receiver ignores old ones. All ticks of one `every` have the same number.
- **Missed ticks** of a fixed rate come as one message with a count, and the next tick is on the grid again. After a pause, a burst of old ticks would only add load.
- **A fixed delay** counts from `pop_due`, so from when the message is sent. The timer cannot know when its receiver is done.
- **A deadline past `u64.MAX` never comes.** Taking `u64.MAX` instead would be early, and an error would be one more case for something 584 years away. The timer stays armed, so `cancel` and `len` treat it like any other.
- **A period of 0** breaks the contract of `every`, as 0 workers do for `run_pool`.

**Consequences.**
- Equal deadlines come out in no promised order: `TimerHeap` sorts them by slot. `Timers` does promise one.
- Messages have to be plain values, because `every` sends copies. A linear one, such as a reply handle, can go into `Timers`.
- Replacing or cancelling discards the message of the old timer.

**Checked by** a property test against a plain list, which steps through missed ticks one at a time. The clock jumps, steps back, and comes near `u64.MAX`. It caught each of six mistakes that we planted.

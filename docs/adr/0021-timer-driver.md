# 21. Keyed timers: the driver

**Decision.** `TimerDriver.run` serves all timers of a `TimerDriver` in one task. It waits on a channel of orders with `recv_timeout` until the next deadline, so an order wakes it as well as a deadline. There is no polling. When a timer is due, it sends a message with `try_send`.

**A full destination.** The message goes to `refused`, a second channel that the caller owns. If that has no room either, the driver keeps the message and returns it in its report. So the driver never waits and loses nothing. The price is memory: a timer that repeats while nobody reads fills it without a limit, and the docs say so. Trying again later was rejected, as it needs an interval and delivers old news.

**A closed destination** ends the driver, because nobody will ever listen again. The message in hand goes to `refused`. The driver only finds out when a timer is due.

- **The caller numbers an arming**, not the driver, so that `after` can return the generation without waiting for an answer. If several tasks arm one key, the order in the channel decides, and that need not be the order of the numbers.
- **Times count from the call**, so orders that wait in the channel make no timer later.
- **Orders are bounded.** Whoever arms a timer waits if the channel is full, but only until the driver has taken one.
- **An order and a due timer take turns**, so neither starves the other, and a `cancel` gets through while many timers are due.
- **`close` ends it at once**, before orders that still wait. A due timer that it has not reached does not fire.
- **`wrap`** makes the destination's message, so the driver needs no actor types and a mailbox may hold linear messages.
- **When the driver ends it closes the orders.** Otherwise whoever arms a timer could wait for ever.

**Checked by** a random script in virtual time, which must give what the core gives, at the exact times, and by tests for each way to end. On real threads, four tasks arm, replace and cancel 8000 keys. Nothing may be lost, doubled or early. Four planted mistakes were caught.

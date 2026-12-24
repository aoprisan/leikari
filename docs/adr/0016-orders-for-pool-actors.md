# 16. Restarting and stopping one pool actor

**Decision.** `Pool.restart(actor)` gives one actor fresh state, also one that has ended. `Pool.stop(actor)` ends one after the message in hand. The other actors go on.

**Why.** An actor that gave up was gone for as long as its pool. One bad device among thousands meant a new pool, or living without it.

**Mailboxes no longer close.** A closed channel cannot be opened again, so an actor that has ended refuses senders by a mark. Its mail moves to a second channel, which also lets go of senders that wait for room: their message then counts as unread. A revived actor handles that mail first.

**One number per actor carries the orders.** It only goes up: odd means stop, even means start over. So the latest order counts, no lock is needed, and a worker sees how many restarts it has missed. The mark of an actor that ended by itself names the order it ended under, so a newer order lifts it at once, before any worker has looked.

**Same promise as in a group** (ADR 13). What is sent after `restart` has returned meets fresh state. The worker reads the order again with the message in hand.

**Closing.** Mail put aside is not counted as open, or a pool with an ended actor would never close. A revival counts it in again, and a restart is itself counted until followed, so the pool cannot close in between. `restart` on a closing pool does nothing and says so.

**A clean history** for an actor that had ended: with the old one, the next crash would end it again. A running actor keeps its history.

**A restart of the whole pool by its group revives nobody.** An actor may have ended because it was done.

**Cost.** Two atomic reads per send and two per message handled, lost in the noise of the benchmark.

**Checked by** a model of the protocol (not the code) with five broken variants, seed-swept tests, and a stress test on real threads. The stress test found an actor that ended a second time with old mail left, which kept the pool open forever. The model finds it too and keeps it as a variant.

# 4. Groups

**Decision.** A `Group` is shared by several `Group.run` calls, each in a fork of the caller. Children are numbered in start order.

- **One limit.** Crashes of all children count against one history. One too many ends the crashed child with `GaveUp` and shuts the group down.
- **One-for-all** marks every running child as outdated. Each child looks at its mark before a wait and again before it handles a message, and rebuilds its state if it is set. So a message sent after a restart never meets older state.
- **Shutdown** goes from the highest number down. A child serves until all later ones have gone, so later children may depend on earlier ones to the end.
- **Mailboxes** are never touched. Queued messages go to the rebuilt child, or stay with the caller after shutdown.
- **A child that ends by itself** is not restarted and does not disturb the rest.

**Why not a list of children?** Closures are second-class in Blood and children have different message types, so a group cannot store them. Separate forks keep each child typed.

**Polling.** Waiting children look up every 5 ms. `wait_any` could watch two sources at once, but it needs `Poll`, can fail, and ignores cancellation on VM fibers, which would cost us the deterministic tests.

**Checked by** a model that drives the library's own `Roster`, with seven broken variants, and by seed-swept tests of real actors.

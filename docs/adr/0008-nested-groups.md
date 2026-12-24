# 8. Nested groups

**Decision.** `Group.run_group` runs a whole group as one child of another. Its `body` starts the inner children in a scope of its own and returns when they have ended, so the tree of groups is a tree of scopes.

- **Up:** an inner group that gives up is one crash of its seat. The outer policy and strategy decide. A restart calls `body` again with a new group and a clean history.
- **Down:** a crash that restarts the seat, or a shutdown that has reached it, shuts the inner group down in reverse order. After a crash `body` then runs again.
- **Same promise as in one group.** No inner child handles anything sent after a crash above on old state. If it already holds such a message, it rebuilds, handles it, and leaves.

**How.** The inner group holds a view of the outer one and asks it, outermost first, whenever a child looks up. The news moves down under both locks, always taken from the top, so no child can act between the two. A task that watches the outer group and passes news on would be up to 5 ms late, and that would break the promise.

**The inner group is ended, not patched.** Marking its children as outdated would be less work, but would not bring back those that had ended or clear the crash history.

**Cost.** Every look up takes one more lock per level. A branch uses a thread of its own besides those of its actors. When several levels restart at once, a lower branch may be started again just before its parent ends.

**Cancellation** is read from the children's exits, because `scope_cancelled` is always false on the VM.

**Changed on the way.** A child of a group that is shutting down no longer rebuilds outdated state unless it still has something to handle.

**Checked by** a model of a group nested between two actors, with four broken variants, and by seed-swept tests up to three levels deep.

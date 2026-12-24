# 10. A log of crashes

**Decision.** Groups and pools keep their latest 256 crashes: who, when, why, and what followed. `next_crash` takes out the oldest one unread, without waiting.

**Why.** A restart used to swallow the reason. Only the crash that ended an actor for good was visible, in its `Exit`, and only after it had ended.

**Pulled, not pushed.** A callback would run user code between a crash and its restart, and closures cannot be stored in 0.0.22 anyway. A channel from the caller would have to block or drop when full, and would add an argument to every `run`.

**Bounded.** When the log is full the oldest entry goes. `seq` counts all crashes, so a gap shows how many were lost. An actor that crashes in a loop must not eat the memory of a program that never looks.

**One log per tree.** A nested group is gone after each restart of its branch, and its log would go with it. So crashes climb to the outermost group, with a path that gains one number per level.

**Not listed:** siblings that restart along with a crash, since the strategy says who they are, and actors under plain `run`, where the handler that returns `Crash` is the caller's own code.

**Checked by** a property test of the log against a plain account of it, and by tests of groups, trees and pools.

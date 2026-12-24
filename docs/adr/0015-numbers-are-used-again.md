# 15. A child's number can be used again

**Decision.** Once a child has ended, another may start under its number. Before, each number was good for one `Group.run`.

**Why.** With `Group.stop` a group can follow a device that is unplugged, but not one that is plugged in again. Spare numbers would run out, and a new number would change the child's place in the shutdown order and under `RestForOne`.

**Only one at a time.** Two children under one number at once still trap: `stop`, `restart` and the crash log could not tell them apart. So the caller joins the old one first. Waiting inside `Group.run` for the number to become free would hide a child that never ends.

**What the new one gets.** Fresh state, and whatever its mailbox holds. A stop or restart meant for the one before does not concern it.

**What goes on.** The group's crash history. Otherwise starting a child anew would be a way around the limit.

**What is lost.** The trap for a number used twice by mistake, when the first child has already ended.

**Checked by** the group model, where new children may start at any time, with a broken variant whose new child inherits a stop, and by seed-swept tests that stop and start an actor, a branch and a pool repeatedly.

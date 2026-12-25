# 18. Wake one worker at a time

**Decision.** Workers of a `Pool` with nothing to do no longer wait on the line of actors itself. They wait for a bell. Whoever puts an actor in line rings, but only if a worker rests and nobody else has rung since the last one came. A worker that was woken takes an actor, and rings for the next worker if more are waiting.

**Why.** Waiting on the line meant one wake-up for each actor in it, and waking a thread takes far longer than handling a small message. When one thread sends to many actors, the first worker awake often does the work of several.

**The rules**, each of which the model needs:

- A worker says that it rests, and then looks at the line once more. A sender puts the actor in line, and then looks for resting workers. Fences on both sides, as in ADR 5, so one of them sees the other.
- A woken worker first allows new rings, and then looks at the line.
- It rings for the next one before it runs the handler, which may be slow.

**Result.** One thread sending to 8 to 200 actors: 7500 to 8100 ns per message before, 1200 to 3900 ns after, with much noise. Backlogs and rings cost the same as before.

**Rejected.** Not calling the next worker, or only from 2 or 8 waiting actors on, was slower in most runs, and would leave work beside a sleeping worker. Spinning before the sleep: see ADR 17.

**Checked by** a model of the protocol (not the code) with four broken variants. It has no timeout, so the rules hold without the look every 5 ms. A test on real threads fails if the bell never rings.

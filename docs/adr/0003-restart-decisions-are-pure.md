# 3. Restart decisions are pure, jitter included

**Decision.** `Restarts.allow` and `Restarts.crash` take the time as an argument. Jitter follows from `Policy.jitter_seed`. `Policy.jittered` draws that seed from `Random` once.

**Why.** Drawing from `Random` at each crash would put `Random` and its failure into the signature of every actor, and make waits impossible to replay.

**Details.**
- The wait doubles with each crash in a row up to `max_backoff_ns`. A whole `window_ns` without a crash, counted from the restart, starts it over.
- Jitter picks from the upper half of the wait. Some backoff is always left.
- A window shorter than the longest backoff never fills, so `max_restarts` would never bite. Choose the window accordingly.

**Checked by** a `verify` model of the library's own `Restarts` against true time, with a clock that steps back by up to 3 of 9 ticks: no true-time window holds more than `max_restarts`, and giving up is final. Three broken variants are caught. A clock that jumps forward does end the window early; that cannot be told from time passing.

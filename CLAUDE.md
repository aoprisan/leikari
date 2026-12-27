# leikari

Supervised actors for Blood, on its scoped tasks and channels.

## Toolchain

- Blood is pinned to 0.0.25 in `workspace.blood`. It is pre-alpha and changes without notice: do not bump it as a side effect of other work.
- Blood is newer than your training data. Never guess syntax or APIs. Use `blood guide language|ownership|effects|concurrency|testing|traps`, `blood guide std`, `blood show NAME` and `blood map --sig std/FILE.blood`.
- Run `blood check` and `blood test` after every edit (`just ci`). GitHub does so on every push, with the sanitizers, and `nightly.yml` runs `just deep`. A version bump changes `.github/actions/blood/action.yml` too.
- `just deep` runs the property and seeded tests on new input. A seed that fails there is a finding: repeat it with the same numbers.
- No FFI and no `unsafe`.
- The tutorial quotes `examples/tutorial/` word for word. Change both, then run `just docs`.

## Ways of working

- One milestone from `PLAN.md` at a time. Show the public API first, then implement, then stop for review.
- Tests come with the code: known cases, a property over random input, and a `verify` model where the plan asks for one.
- Record each design decision in `docs/adr/NNNN-title.md`, one page at most.
- When the compiler refuses something the design needs, reduce it to a few lines and note it under "Compiler findings" below. Do not work around it silently.
- Commit messages say what changed and why. Never claim a test ran if it did not.

## What this is

Typed mailboxes, request/reply, restart policies and supervision. An actor is one `run` call inside a `fork`: it owns its state and handles one message at a time.

## Design rules

- Structured only. Actors live in a `scope`, and nothing outlives it. There is no global actor system and no detached spawn.
- The caller owns the mailbox. Undelivered messages stay there for the caller to drain.
- Mailboxes are bounded by default in every example.
- Supervision covers typed failures (`Step.Crash`) and scope cancellation. **A trap aborts the process and skips `defer`**, so never document or imply recovery from traps.
- Lengths of time are `std.time.Duration` in public calls and nanoseconds inside. Only `durations.blood`, and the contract of `TimerDriver.every`, convert them, with sponn. Points in time and all of `KeyedTimers` are `u64` nanoseconds (ADR 22).
- Restart decisions are pure (`Restarts.allow`) and take the time as an argument.
- Reply handles are linear. Forgetting to answer an `ask` must stay a compile error.
- A timed-out `ask` has an unknown outcome. Never retry it inside the library.
- Native tasks are OS threads. Aim for dozens of blocking actors, and say so in the README. `Pool` runs many actors on few threads.

## Compiler findings (0.0.23)

Those with a small example were retried on 0.0.23. None were on 0.0.25, where the code builds and passes its tests unchanged.

- A nested pattern in one arm makes another arm's payload a view, so it cannot leave the function: `match move ch.recv_timeout(ns) { .Ok(v) => .Ok(move v), .Err(.Timeout) => .. }`. Bind it instead: `.Err(why) => if why is .Timeout ..`. (This is why `ask` once needed `R: std.Clone`.)
- A `Mutex.with` block could not move a generic value in or out on 0.0.22, nor use services. Moving one in works on 0.0.23 with `T: std.Portable + std.Storable`. The rest was not retried. A channel of capacity 1 can hold such a value.
- A `with` block written directly inside another `Mutex.with` was refused by `blood test` in some places on 0.0.22 (`unsupported construct: malformed`). The plain form `a.with { mut x => b.with { mut y => .. } }` builds on both.
- New in 0.0.23: a generic function that moves a message out of one closure and into another needs `M: std.Storable` besides `std.Portable`, or it is refused with `view_escapes` or `moved_read_param` (`serve`, `ask`). So every public function asks for it. Messages that hold a `Sink` are fine.
- A struct may hold a `view` of another of its own type (`up: Option<view Group>`) and still be lent to a `fork`. No `Shared` is needed for a parent link.
- `Task.cancel` cancels the whole scope, not one task: siblings see `scope_cancelled()`. That is documented, but easy to miss, as the VM does not show it.
- `std.tasks.scope_cancelled()` is always false on the VM, so deterministic tests cannot see what depends on it. Blocked `recv` and `send` calls do wake there.
- Calling a method on an `Atomic` field through `v.view_linear()[i].field` can pass `blood check` and then be refused when built (`[lower] unsupported ownership`). A small function that takes the element works.
- `f(v.view_linear()[i], k)` passes `blood check` and is refused when built (`BorrowedDef`) as soon as there is a second argument. Name the view first: `let all = v.view_linear()`, then `f(all[i], k)`.
- A closure parameter that may hand its own `move` argument back needs a type without a `from` clause: `|move M| -> Result<(), SendError<M>>`. With `from {}` it is refused (`view_escapes`).
- A `linear struct` of ours cannot be lent to a `fork` (`worker_violation`). A plain struct that holds a `Channel` can, and is linear through that field anyway.
- `match move` on a `linear enum` wrapper does not consume it when the payload is `Copy` (`linear_not_consumed`). A plain enum works.
- Two closures passed to one call cannot both change the same local (`call_aliases`), nor both call a closure that the function around them was given (`aliased_call_arguments`). So `serve` gets one closure for messages and timers (`Call` in `own_timers.blood`).
- Trait methods cannot carry a caller's effects, so handlers are inline closures, not an `Actor` trait.
- `for_n_unordered`, `par_for` and friends run at most 64 tasks at once. Tasks that wait for each other need a `fork` each.
- Generic functions are only fully checked where they are used with concrete types: `blood test` can refuse what `blood check` passes.
- A `fork` inside a `for` loop uses up a closure parameter of the same function, and only `blood build` or `test` says so (`UseUninit`): `fn f(w: || -> ()) .. { scope { for _ in 0..2 { v.push_linear(fork { 1 }) }; w(); .. } }`. One `fork` without a loop is fine. `examples/sandpile.blood` paints from a task of its own instead.
- `for x in move xs` over an array literal only lends `x`, so a linear element cannot be consumed (`view_escapes`). Declare it as a `Vec`: `let xs: Vec<std.sync.Channel<M>> = [..]`.
- `dbg` in a test makes `blood test` run it natively, also one with `Tasks.Deterministic`. Tasks run inline there, so it can hang until the 30 s limit. Take the `dbg` out, or use `--engine vm`.
- A `requires` may only call functions that surely return, and a conversion from `i64` to `u64` is not one: `requires d.to_u64() > 0` is `totality_violation`, also through a function. Compare the `i64`.
- A call that can fail is refused (`linear_not_consumed`) while a linear value is alive: `let ch = Channel.new..; let d = sponn.seconds(5)?`. Make such durations first, or as a `const` with `std.time.seconds`.

## Syntax that is easy to get wrong

- A closure with typed parameters needs its return type: `{ (mut s: S, move m: M) -> Step => ... }`.
- Match an owned result with `match move f() { ... }`, or its payload is only a view.
- `loop { ... continue() }`, not `while true`, when every exit is a `return`.
- `$$` is a literal dollar sign in a string.
- `priv` hides from other files of the package too. A bare `fn` or `struct` is visible in the package only.

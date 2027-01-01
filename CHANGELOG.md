# Changelog

Versions follow [Semantic Versioning](https://semver.org). Before 1.0 a minor version may break something; it says so here.

## 0.2.3 (2027-01-01)

For Blood 0.0.30. The library is the same as in 0.2.2.

## 0.2.2 (2026-12-30)

For Blood 0.0.28. The library is the same as in 0.2.1.

## 0.2.1 (2026-12-30)

For Blood 0.0.27. The library is the same as in 0.2.0.

## 0.2.0 (2026-12-29)

For Blood 0.0.26. Version 0.1.0 does not compile with it.

- **May break:** the state of an actor must now be `std.Storable`, for `run`, `run_timed`, `run_keyed`, their versions in `Group`, and `Group.run_pool`. Blood 0.0.26 asks for it. A state that borrows from something else no longer compiles; other states need no change.

## 0.1.0 (2026-12-26)

The first release, for Blood 0.0.23.

- `run`, `run_timed` and `run_keyed`: one actor with restarts, backoff and timers.
- `Group`: supervision with one-for-one, one-for-all and rest-for-one, nested groups, and a record of crashes.
- `Pool`: many actors on few threads.
- `ask` and `answer`, where forgetting to answer does not compile.
- `TimerDriver` and `KeyedTimers`: many timers by key.

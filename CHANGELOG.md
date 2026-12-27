# Changelog

Versions follow [Semantic Versioning](https://semver.org). Before 1.0 a minor version may break something; it says so here.

## Unreleased

For Blood 0.0.25. No code had to change.

## 0.1.0 (2026-12-26)

The first release, for Blood 0.0.23.

- `run`, `run_timed` and `run_keyed`: one actor with restarts, backoff and timers.
- `Group`: supervision with one-for-one, one-for-all and rest-for-one, nested groups, and a record of crashes.
- `Pool`: many actors on few threads.
- `ask` and `answer`, where forgetting to answer does not compile.
- `TimerDriver` and `KeyedTimers`: many timers by key.

# Sprint 462 — SessionRecord subclasses the kernel Record (stage 10, wave C, card C1)

```yaml
---
id: 462
status: pending
phase: substrate-refactor-record (sequence stage 10 — reading the record)
pass_kind: architecture
depends_on: [461]
plan: stage-10 breakdown wave C; design r4:841-847
---
```

## scope

`SessionRecord`, `Turn`, `turns()`, `turn_replies`, `turn_pairings` and the `is_final_reply` rule already exist (`session/record.py`), and `turn_replies` already folds through `SessionRecord(events).turns()` — the one turn definition. The residual, which the code's own docstrings name ("Does not yet subclass the kernel `Record` — the rebase is stage 10"), is the rebase: make `SessionRecord` subclass the `Record` sprint 457 built, so it shares the cached frames, the blob resolver and the firing index instead of carrying its own `_events` iterable (design r4:845).

- `class SessionRecord(Record)`: construct from a `Record` source via `Record.of` (a `Record`, a path, or an envelope iterable), dropping the private `_events` slot and the ad-hoc `__init__`. `turns()` folds the record's events (`self.events()` or the cached frames), building the same `Turn` objects — the `UserMessage`-opens / `ModelReply`-joins / `is_final_reply` / `ModelThinking` / implicit-turn logic is UNCHANGED.
- The callers keep working: `turn_replies`/`turn_pairings` (`vocabulary.py`, `record.py`), `delegate.py`'s `turn_replies` import, and any `SessionRecord(...)` builder in `session/__init__.py` pass their source through `Record.of` (they pass iterables/paths today) and are otherwise unchanged. Remove the two "does not yet subclass — stage 10" docstring lines.
- `slice_kind_matches` (`context_slice.py:23`) is a per-ENVELOPE kind matcher that already uses the shared `is_final_reply` rule — it is NOT a turn fold; leave it.

Behaviour-preserving: `turns()` produces the same `Turn` objects and `turn_replies` the same `(seq, text)` on every session record. BLOB SUBTLETY: `Record.events()` resolves blobs by default — the reply text of a >16 KiB `ModelReply` must come out exactly as `turn_replies` gave it before (match the old resolution behaviour; if the old path read unresolved stubs, read the same, else resolve). If a turn's reply text would change for a large payload, align the resolution.

## prerequisites

- 461 (`Record` with cached frames, `events()`, `Record.of`; the read model complete).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage10-record/BREAKDOWN-2026-12-03-stage10-record.md`.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` — § "Turn reconstruction" (`:841-847`).
- `src/substrate/record/read_model.py` (`Record`, `Record.of`, `events()`/`events_raw()`, the frame cache).
- `src/substrate/topologies/session/record.py` IN FULL — `SessionRecord`, `Turn`, `turns()`, `_TurnBuilder`, `is_final_reply`, `turn_pairings`.
- `src/substrate/topologies/session/vocabulary.py` (`turn_replies`), `src/substrate/topologies/tool_loop/delegate.py` (its `turn_replies`/`SessionRecord` use), `src/substrate/topologies/session/__init__.py` (any `SessionRecord(...)` construction), `src/substrate/topologies/session/context_slice.py` (`slice_kind_matches`, left as-is).
- The session-turn / turn_replies / delegate tests.

## signal contract

### Emits
No new tag. The record is untouched; `turns()` and `turn_replies` outputs byte-identical.

### Invariants
- `SessionRecord(Record)` shares `Record`'s loaded frames and blob resolver; it no longer carries its own `_events` iterable; `turns()` folds the record's events into the same `Turn` objects.
- `turn_replies`/`turn_pairings` and the delegate/session callers give the same results; `slice_kind_matches` is unchanged; the reply text of a large `ModelReply` is byte-identical.

## artifact contract

### Files modified
- `src/substrate/topologies/session/record.py` (and `vocabulary.py`/`delegate.py`/`session/__init__.py` call sites if the constructor signature changes)
- the session-turn/turn_replies tests; `WORKING_AGREEMENT.md` if the home note changes

### Content assertions
- `SessionRecord` subclasses `Record`; the "does not yet subclass — stage 10" docstrings are gone; `turns()` reads the record's events, not a private `_events` iterable.
- `turn_replies` still returns `(seq, text)` via `SessionRecord(...).turns()`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py <session-turn/turn_replies/delegate tests> -q` 0, golden master byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0 (it calls `turn_replies`/session reading via the boundary).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test asserts `SessionRecord.of(root).turns()` gives the same `Turn` objects (user text, replies, final reply seq+text, thinking) as the old `SessionRecord(events).turns()` on a committed session record (the `ci_mode` session record and the parked fixture), and `turn_replies` the same `(seq, text)`. A session record with a >16 KiB `ModelReply` yields the same final reply text as before.
- The golden master, the session-turn and delegate tests stay green.

## done criteria

`SessionRecord` subclasses `Record` and shares its frames and blob resolver; `turns()` folds the record's events into the same `Turn`s; `turn_replies`/`turn_pairings`/the callers give byte-identical results; `slice_kind_matches` unchanged; both repos' suites green. Wave C then re-judges the blob caps (C2); wave D is the integration check.

## notes

Behaviour-preserving: `turns()` logic does not change — only its source (a shared `Record` instead of a private iterable). Protect the reply text under blob resolution: `turn_replies` feeds the delegate's answer extraction and the session's final-answer read, so a large reply's text must be identical. If `delegate.py` or `session/__init__.py` built `SessionRecord` from a path or an already-resolved iterable, keep that resolution. Do not touch `slice_kind_matches` or the manifest.

## self-review checklist

- [ ] `SessionRecord(Record)`; no private `_events`; `turns()` folds the record's events into the same `Turn`s; the stage-10-rebase docstrings gone.
- [ ] `turn_replies`/`turn_pairings`/delegate/session callers byte-identical; a large `ModelReply`'s reply text identical; `slice_kind_matches` untouched.
- [ ] Golden master byte-identical; both repos' suites + mypy + lint green.
```

# Sprint 430 — SessionRecord.turns() is the turn definition (stage 7, wave D)

```yaml
---
id: 430
status: pending
phase: substrate-refactor-session (sequence stage 7, wave D — the turn definition)
pass_kind: architecture
depends_on: [429]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Three functions each decide what a turn is by folding over event dicts, and two of them re-encode the same rule. Give the turn one definition: a `SessionRecord` class with `.turns()` returning typed `Turn` objects, and move every reader onto it (Combine Functions into Class, then Substitute Algorithm at each call site). Behaviour-preserving: the golden master and every record byte-identical, no record change, no new tag.

Run as a chain, each step at most two files, the golden master green between steps:

1. **Create** `session/record.py`: a `Turn` (frozen `Struct`, build-time only — never emitted, so it joins no `SESSION_KINDS`, same K266 treatment as `Phase`/`TurnState`) carrying the turn's `index`, its `user_text`, its ordered replies as `(seq, text, stop_reason)`, and the turn's `ModelThinking` frames (the reasoning a model step writes before its reply — sprint 554, § AI; a `ModelThinking` rides a turn and starts no producer, so `.turns()` folds it into the `Turn` and no reply reader depends on it); and a `SessionRecord` wrapping an event iterable with `.turns() -> list[Turn]`. `.turns()` folds the events with the reply rule that lives today in `turn_replies` (a `ModelReply` whose `stop_reason` is not `tool_use`, or an old-record `FinalAnswer`). The stage-10 rebase onto the kernel `Record` is noted, not done here — `SessionRecord` does not subclass `Record` yet.
2. **Move `turn_replies`** (`vocabulary.py:217`) to derive from `.turns()` — `(turn.final_reply_seq, turn.final_reply_text)` per turn — keeping its signature so `delegate.py:176,333` and `runs/run.py:63` are unchanged, or updating those three call sites to `.turns()` directly.
3. **Move `slice_kind_matches`** (`context_slice.py:23`) onto the record's reply rule, so the "`FinalAnswer` in `kinds` also matches a non-`tool_use` `ModelReply`" predicate has one home.
4. **Move `turn_pairings`** (`language_lines.py:167`) to read a `Turn`'s replies, keeping its `(Pairing.FINAL, …)`, `(Pairing.TURN, …)` output; update `language_producer.py:106` and `language_lines.py:92`.

## prerequisites

- 429 (registry split; the session surface settled through wave C).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md` (wave D).
- The design paper r4 § "Turn reconstruction" (`SessionRecord(Record)` adds `.turns()`, Combine Functions into Class + Substitute Algorithm).
- `src/substrate/topologies/session/vocabulary.py` (`turn_replies` and `SESSION_KINDS` — the K266 list `Turn` must stay out of), `src/substrate/topologies/session/context_slice.py` (`slice_kind_matches`, `extract_context_slice`), `src/substrate/topologies/session/language_lines.py` (`turn_pairings`), `src/substrate/topologies/session/language_producer.py` (the `turn_pairings` caller).
- `src/substrate/topologies/tool_loop/delegate.py` (the two `turn_replies` callers) and `src/substrate/topologies/runs/run.py` (the third).
- `src/substrate/topologies/session/__init__.py` — `ModelThinking` (the frozen Struct at `:181`) and `thinking_frames` (`:196`), the per-step reasoning a `Turn` now carries, and the `SESSION_KINDS` membership `Turn` must not join.
- `src/substrate/topologies/session/turn.py` — the K266 pattern (`TYPE_CHECKING` imports, `from __future__ import annotations`) a build-time `Struct` follows to stay off the wire.

## signal contract

### Emits
No new tags. Records byte-identical. `Turn`/`SessionRecord` are build-time types — no Producer emits them, no record carries them.

### Invariants
- `session/record.py` defines `Turn` (frozen Struct, not in `SESSION_KINDS`) and `SessionRecord` with `.turns() -> list[Turn]`.
- `turn_replies`, `slice_kind_matches` and `turn_pairings` each read the turn/reply definition from `SessionRecord`/`Turn`, not a re-encoded fold; the reply rule has one home.
- Behaviour unchanged: the golden master and every record byte-identical; the full non-realmodel suite, conformance and the parked resume pass.

## artifact contract

### Files modified
- `src/substrate/topologies/session/record.py` (new)
- `src/substrate/topologies/session/vocabulary.py`, `context_slice.py`, `language_lines.py`, `language_producer.py`
- `src/substrate/topologies/tool_loop/delegate.py`, `src/substrate/topologies/runs/run.py` (only the `turn_replies` call sites, if moved there)

### Content assertions
- `session/record.py` defines `class Turn(Struct, frozen=True)` and `class SessionRecord` with a `turns` method.
- `grep` shows the reply rule (`stop_reason != tool_use` / `FinalAnswer`) defined once, in `record.py`, and the three readers calling `.turns()` / the record's reply predicate rather than re-folding.
- `Turn` is not in `SESSION_KINDS` (`test_session_prompt_vocabulary_v02` still passes).

### Command exit codes (worker runs the pertinent set; the Supervisor runs the full gate once)
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- The reader tests: the language/relation tests, `test_context_slice*`/`extract_context_slice` tests, the delegate and run tests, and any `turn_replies`/`turn_pairings` test — pass.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.

## observation contract

- The golden master and every session record byte-identical (behaviour-preserving).
- A characterization test (`tests/session/test_session_record_turns.py` or alongside the turn-state test) folds `SessionRecord.turns()` over the committed records and asserts each turn's final reply equals what `turn_replies` returns on the same record — the one definition reproduces the old readers.
- The language-measurement, context-slice and delegate paths green — the readers behave identically through `.turns()`.

## done criteria

`SessionRecord.turns()` is the single turn definition; `turn_replies`, `slice_kind_matches` and `turn_pairings` derive from it; `Turn`/`SessionRecord` are build-time types off the wire; behaviour and records byte-identical; the reader, golden-master, conformance and parked-resume gates green.

## notes

Behaviour-preserving refactor: if the golden master moves or a reader test fails, `.turns()` or a moved call site is not equivalent to the old fold — STOP and report the reader, the old result and the new. Do not change a record or weaken a test. One run of each command; no loop sweeps. Keep `turn_replies`/`slice_kind_matches`/`turn_pairings` names and signatures unless a call site is updated in the same step, so the chain stays green between steps.

## self-review checklist

- [ ] `session/record.py` defines `Turn` (frozen Struct, not in `SESSION_KINDS`) and `SessionRecord.turns()`; the reply rule has one home.
- [ ] The three readers derive from `.turns()`; all their call sites pass.
- [ ] Golden master byte-identical; reader tests + the new characterization + conformance + parked resume green; mypy + lint green.
- [ ] One file per chain step at most two; nothing deleted; no new tag; no record changed.
```

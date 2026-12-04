# Sprint 511 — relocate the 22 session event Structs to `session/structs.py` leaf (stage 12, wave C-2 prerequisite)

```yaml
---
id: 511
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, wave C-2 prerequisite)
pass_kind: architecture
depends_on: [510]
plan: SEQUENCE :247 (module reorganization including intra-session leaf extraction); BLACKBOARD 2026-12-03 ("the event Structs live in `session/__init__.py`, the TOP of the session import graph; the kind constants live in `vocabulary.py`, the LEAF that `session.*` must import from") + 2026-12-04 (wave C-2 unblocked once the Structs sit in a leaf)
cross_repo: substrate only (no substrate-ui file depends on the physical path)
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the change touches.

## Scope

Today the session package's event Structs — the 22 `class X(Struct, frozen=True)` definitions at lines 117–430 of `src/substrate/topologies/session/__init__.py` — sit at the TOP of the session package's import graph. `session/__init__.py` imports its own leaves at the bottom (`language_producer`, `interrupt_fragment_producer`, `session_prompt_producer`, `skills`, `turn`, `transcript`, `views`), so those leaves CANNOT `from . import UserMessage` without a circular-load error. The project's workaround has been to compare event kinds as strings (`e.kind == USER_MESSAGE`), with the constant living in a `vocabulary.py` leaf and a parity test (`tests/test_kind_constants_match_structs_107.py`) pinning each constant to its Struct's `__name__`. Wave C-2 (delete those string constants and use `Struct.__name__`) is blocked by that circular-load constraint.

This card makes the Structs importable from a leaf. It moves ONLY the 22 Struct class definitions to a new `src/substrate/topologies/session/structs.py`. `session/__init__.py` re-exports every name so `substrate.topologies.session.SessionStarted` still resolves at exactly the same dotted path. Helpers that sit between the Struct defs (`thinking_frames`, `background_notice`, `run_notice`, `_next_moves`, `_NOTICE_CAP_CHARS`) stay in `__init__.py` — they format caller-visible strings, they are not data types, they do not need to be in a leaf.

**The 22 Structs to move** (verify by grepping `^class [A-Z][a-zA-Z]+\(Struct` in `session/__init__.py`; the count must be 22):

`SessionStarted`, `UserMessage`, `ModelReply`, `ModelThinking`, `BackgroundTaskEnded`, `Park`, `Returned`, `SessionEnded`, `SessionEndRequested`, `InterruptRequested`, `FileWritten`, `SessionChanged`, `HarnessToolCall`, `HarnessToolResult`, `SessionWarning`, `PromptFragment`, `PromptComposed`, `LanguageProfile`, `LanguageDrift`, `ReportWritten`, `TopologyRunStarted`, `TopologyRunEnded`.

**The helpers that STAY in `session/__init__.py`** (do NOT move these):

- `def thinking_frames(thinking, turn_index, step) -> list[ModelThinking]` (around line 179).
- `def background_notice(e: BackgroundTaskEnded) -> str` (around line 216).
- `_NOTICE_CAP_CHARS = 4000` (around line 230).
- `def run_notice(e: TopologyRunEnded) -> str` (around line 233).
- `def _next_moves(e: TopologyRunEnded) -> str` (around line 248).
- The `# Event Structs — the session vocabulary ...` comment block above the first Struct: COPY it to the top of `structs.py` as the module docstring/preamble; the copy in `__init__.py` is removed with the Structs.

**Create `src/substrate/topologies/session/structs.py`** with:

- SPDX header + copyright (match other `session/*.py` files' headers byte-for-byte).
- A module docstring explaining this file holds the session event Structs so leaf consumers can import them without the `session/__init__.py` circular load (one paragraph; two to four sentences).
- `from __future__ import annotations` (REQUIRED — `ModelReply.thinking: list[ModelThinking]` has a forward reference; `TopologyRunEnded.report: ReportWritten | None` references a Struct declared later in the file; `__future__.annotations` keeps the current deferred-annotation behaviour).
- `from msgspec import Struct`.
- Exactly the enum imports the 22 Structs need, taken from `session/__init__.py`'s current `from .vocabulary import (…)` block. Grep each Struct body to see which names from `vocabulary` it references (likely: `RunOutcome`, `SessionEndReason`, `TaskStatus` — verify). Only import what is actually used in the Struct defs.
- Any other imports the Struct bodies need. Candidates: `TaskStatus` from `..tool_loop.background` (used in `BackgroundTaskEnded`). Grep each Struct body; do NOT guess.
- The 22 class definitions, copied VERBATIM (every line, every comment, every default value, every field ordering, every `frozen=True`/`omit_defaults=True` flag) in the SAME ORDER they appear in `__init__.py` today. Byte-identical class bodies are what keeps the wire records byte-identical.
- `__all__` listing the 22 Struct names in the same order.

**Update `src/substrate/topologies/session/__init__.py`**:

- Remove the 22 class definitions (and ONLY the class definitions — do not touch the helpers between them).
- Remove the `# Event Structs — the session vocabulary ...` comment block that introduces the moved region.
- Add at the top of the file, immediately after the existing imports (just before the first non-import line), a single `from .structs import (…)` block listing all 22 names in the same order as `structs.py`'s `__all__`. These are standard module-level imports, NOT `noqa: E402`-bypassed late imports; they sit with the other regular imports.
- If `__init__.py` has an `__all__` list anywhere, confirm the 22 names stay in it (so `from substrate.topologies.session import *` still works). Grep to check.
- The helpers that reference moved Structs (`thinking_frames` → `ModelThinking`; `background_notice` → `BackgroundTaskEnded`; `run_notice` and `_next_moves` → `TopologyRunEnded`) now resolve the names via the module-level re-import at the top. No change to the helper bodies.
- Any `from .vocabulary import …` entries that were SOLELY used by the moved Structs can be trimmed from `__init__.py`'s existing imports IF they have no other user in the file. Grep before trimming; leave the import line alone if any non-Struct code in `__init__.py` still uses the name.

**DO NOT TOUCH:**
- The leaf modules (`handoff.py`, `language_lines.py`, `language_view.py`, `language_producer.py`, `views.py`, `turn.py`, `transcript.py`, `config.py`, `context_slice.py`, `registry.py`, `run.py`, `delegate.py`, `ci.py`, `record.py`, `skills.py`, `session_prompt_producer.py`, `mcp_channel.py`, `model_class.py`, `environment.py`, `roles.py`, `interrupt_fragment_producer.py`, `context_windows.py`, `vocabulary.py`, `views.py`). This card does NOT change their imports — they continue to use the string constants from `vocabulary.py`. Wave C-2 (next card) deletes the string constants and switches leaves to `from .structs import …`; it is OUT OF SCOPE here.
- The `vocabulary.py` string constants (`SESSION_STARTED = "SessionStarted"` etc.). Those stay today; wave C-2 deletes them.
- `tests/test_kind_constants_match_structs_107.py`. Wave C-2 retires it.
- The wire names on the record. Every Struct's class name stays identical; the on-disk kind strings are byte-identical.

## The invariant (read before the first edit)

After your changes:
- `grep -c '^class [A-Z][a-zA-Z]*(Struct' src/substrate/topologies/session/__init__.py` returns `0`.
- `grep -c '^class [A-Z][a-zA-Z]*(Struct' src/substrate/topologies/session/structs.py` returns `22`.
- `python -c "from substrate.topologies.session import SessionStarted, UserMessage, TopologyRunEnded; print(SessionStarted.__module__, UserMessage.__module__, TopologyRunEnded.__module__)"` prints three times `substrate.topologies.session.structs` (the Structs' real home is the leaf; Python's MRO/metaclass behavior makes `__module__` reflect where `class` was declared).
- `python -c "import substrate.topologies.session as s; from substrate.topologies.session.structs import SessionStarted as X; assert s.SessionStarted is X; print('ok')"` prints `ok` — the re-export preserves identity.
- Golden master byte-identical, no record regenerated (on-disk kinds equal `Struct.__name__`; those names are unchanged).

If any of these fail, STOP and report.

## Prerequisites

- 510 closed (BLACKBOARD 2026-12-04, substrate commit `d6d19c5a`): the intra-`topologies/` DAG is enforced by the lint gate; adding a new leaf inside `session/` is covered by the existing contracts.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `src/substrate/topologies/session/__init__.py` — the full file (2150 lines). The 22 Structs sit at lines 117–430; the helpers (`thinking_frames`, `background_notice`, `run_notice`, `_next_moves`) interleave with them; the late leaf imports sit at the bottom (lines 2086+); `__all__` (if any) sits somewhere; the imports block sits at the top. Know ALL of this before touching any line.
- `src/substrate/topologies/session/vocabulary.py` — confirm the enum classes (`RunOutcome`, `SessionEndReason`, etc.) the Structs reference.
- `src/substrate/topologies/tool_loop/background.py` — confirm `TaskStatus` is defined here if `BackgroundTaskEnded` uses it.
- Any session leaf that already does `from . import <StructName>` as a sanity check for the public re-export (if it exists; this card does not change leaf imports, only the __init__ shape). Grep: `grep -rnE 'from \.(\.| )import (SessionStarted|UserMessage|ModelReply|' + ... + ')' src/substrate/topologies/session/`.
- `tests/test_kind_constants_match_structs_107.py` — read in full; it must continue to pass with the Structs at the new location (it imports `from substrate.topologies import session as s` and reads `s.SessionStarted`; the re-export in `__init__.py` makes this work unchanged).

## Signal contract

### Emits

No new tag. Every committed record byte-identical. Every Struct's `__name__` unchanged.

### Invariants

- 22 class definitions moved verbatim; 0 class bodies altered in content or field order; 0 `frozen=True`/`omit_defaults=True` flags changed.
- `substrate.topologies.session.SessionStarted` resolves to the same Struct class (by identity) as `substrate.topologies.session.structs.SessionStarted`.
- No session leaf imports change in this card; the string-constant workaround stays in place until wave C-2.
- `tests/test_kind_constants_match_structs_107.py` still passes.
- `lint-imports` passes with `3 kept, 0 broken.`.
- Every record on disk byte-identical.

## Artifact contract

### Files modified / created

- `src/substrate/topologies/session/structs.py` — NEW file with the 22 Struct defs + the preamble/docstring + enum imports.
- `src/substrate/topologies/session/__init__.py` — the 22 Struct defs removed; one new `from .structs import (…)` block added near the top; helpers left in place; any Struct-only `from .vocabulary import …` names trimmed if unused elsewhere.

### Content assertions

- `test -f src/substrate/topologies/session/structs.py`.
- `grep -c '^class [A-Z][a-zA-Z]*(Struct' src/substrate/topologies/session/__init__.py` returns `0`.
- `grep -c '^class [A-Z][a-zA-Z]*(Struct' src/substrate/topologies/session/structs.py` returns `22`.
- `grep -n '^from \.structs import' src/substrate/topologies/session/__init__.py` finds one line listing all 22 names.
- Each of the 22 Struct names appears in BOTH `structs.py`'s `__all__` AND the `__init__.py` `from .structs import` line (symmetric lists).

### Command exit codes

Run on this machine from the substrate worktree root. Each must exit 0 before close.

- `.venv/bin/python -c "from substrate.topologies.session import SessionStarted, UserMessage, ModelReply, ModelThinking, BackgroundTaskEnded, Park, Returned, SessionEnded, SessionEndRequested, InterruptRequested, FileWritten, SessionChanged, HarnessToolCall, HarnessToolResult, SessionWarning, PromptFragment, PromptComposed, LanguageProfile, LanguageDrift, ReportWritten, TopologyRunStarted, TopologyRunEnded; from substrate.topologies.session.structs import SessionStarted as X; assert SessionStarted is X; print('identity ok')"` — must print `identity ok`.
- `.venv/bin/python -m pytest tests/test_kind_constants_match_structs_107.py -q` — 0 failures (the parity test still holds).
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 3 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.

## Observation contract

The golden master is byte-identical: every Struct's `__name__` is unchanged (that is the on-disk kind). Session consumers that do `isinstance(e, SessionStarted)` or `from substrate.topologies.session import SessionStarted` continue to resolve the same class object via the re-export. The parity test at `tests/test_kind_constants_match_structs_107.py` passes without edit.

## Done criteria

`src/substrate/topologies/session/structs.py` holds the 22 event Structs; `src/substrate/topologies/session/__init__.py` no longer defines them and instead re-exports them from `structs`. The helpers between the Struct defs remain in `__init__.py`. Every importer of `substrate.topologies.session.<StructName>` continues to work. The golden master, conformance, full non-realmodel suite, mypy, ruff, and all three import contracts are green.

## Notes to the builder

- This is a Move Function refactor, not a redesign. Copy the Struct bodies VERBATIM. Do not reorder fields. Do not rename anything. Do not change `frozen=True` / `omit_defaults=True` flags. Do not add docstrings to Structs that did not have them. Do not add type annotations that were not there.
- `from __future__ import annotations` is REQUIRED in `structs.py` because `ModelReply.thinking` is annotated `list[ModelThinking]` and `ModelThinking` is defined AFTER `ModelReply` in the current file order; preserving that order inside `structs.py` only works with deferred annotations.
- Move the comment block `# Event Structs — the session vocabulary ...` from `__init__.py` to the top of `structs.py` as part of the module docstring/preamble — it describes exactly what `structs.py` now holds.
- The late leaf-imports at the BOTTOM of `__init__.py` (the `# noqa: E402` block at line 2086+) stay EXACTLY where they are — do not fold them up, do not reorder them.
- `__init__.py`'s `from .structs import …` block goes ABOVE the first non-import line (today that is `_NOTICE_CAP_CHARS` at line 230 after the removal of the 22 class defs — but you will have removed those). Put it with the other `from .` imports at the top of the file.
- If you find that a Struct body references something defined ELSEWHERE in `__init__.py` (not another Struct in the moved set, not a vocabulary enum, not `TaskStatus` from tool_loop), STOP and report — that would mean the move has a hidden dependency the card did not foresee.
- If `lint-imports` reports a broken contract after your edit, STOP and name the broken edge. `structs.py` should sit inside the `session` layer; its imports are stdlib + `msgspec` + `.vocabulary` + possibly `..tool_loop.background`. All of those are either leaf-of-session or below it in the DAG, so no contract should break. If one does, the import you added is wrong.
- Do NOT edit any leaf module in this card. Wave C-2 is a separate sprint.
- Do NOT edit `tests/test_kind_constants_match_structs_107.py`. It is the regression guard.
- Commit exactly once in the substrate worktree with message form `session: relocate the 22 event Structs to a session/structs.py leaf (sprint 511, wave C-2 prerequisite)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `session/structs.py` holds exactly 22 Struct class defs, byte-identical to their previous bodies in `__init__.py`.
- [ ] `session/__init__.py` has 0 `class X(Struct…)` defs and one `from .structs import (…)` block listing all 22 names.
- [ ] Every helper that referenced a moved Struct still resolves (`thinking_frames`, `background_notice`, `run_notice`, `_next_moves` all compile; mypy has 0 errors).
- [ ] `substrate.topologies.session.SessionStarted is substrate.topologies.session.structs.SessionStarted` is True.
- [ ] `tests/test_kind_constants_match_structs_107.py` passes with no edit.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; conformance 0 failed; mypy 0 errors; `lint-imports` 3 kept, 0 broken; ruff clean.
- [ ] One commit (substrate only), no attribution footer, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The substrate commit SHA.
- The identity check output (`identity ok`).
- The content-assertion counts (`0` class defs in `__init__.py`; `22` class defs in `structs.py`).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not `session/__init__.py` or `session/structs.py`, with its reason.
- Any Struct body you found referencing a name defined outside the moved set, outside `vocabulary`, and outside `tool_loop.background` — this card does not expect any; report if one appears.

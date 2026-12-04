# Sprint 505 — move `delegate` into `session/` (stage 12, cycle break step 3)

```yaml
---
id: 505
status: closed
phase: substrate-refactor-record (sequence stage 12 — module organization, cycle break)
pass_kind: architecture
depends_on: [504]
plan: SEQUENCE :247 (remove the session/tool_loop/session_registry/runs cycles); design r4:570 cause 2, r4:542 (application support moves into the layer that uses it); BLACKBOARD 2026-12-03 cycle-break order step 3
cross_repo: substrate + substrate-ui (one boundary line)
---
```

## Context the builder reads first

You are a builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the move touches.

## Scope

After sprint 504, `session_registry.py` lives at `src/substrate/topologies/session/registry.py`. The next step closes the cross-package session↔tool_loop cycle (design r4 cause 2): `delegate.py` reaches up from `tool_loop/` into `session/*` at module level, and `delegate` is itself a session operation (it starts a child session). The cure (r4:542) is to move `delegate` into `session/`, so the only edges between the two packages run down (session → tool_loop), not up.

**Move (`git mv`):** `src/substrate/topologies/tool_loop/delegate.py` → `src/substrate/topologies/session/delegate.py`.

**Convert the file's own imports** (`delegate.py` currently at `tool_loop/`):
- `from ..session.context_slice import extract_context_slice` → `from .context_slice import extract_context_slice`.
- `from ..session.vocabulary import DELEGATE_SLASH_SOURCE, turn_replies` → `from .vocabulary import DELEGATE_SLASH_SOURCE, turn_replies`.
- `from ..session.registry import SessionEndedMidTurn, SessionManifest, SessionRegistry` → `from .registry import SessionEndedMidTurn, SessionManifest, SessionRegistry`.
- `from .tools import TOOL_NAME_DELEGATE, Tool, ToolContext` → `from ..tool_loop.tools import TOOL_NAME_DELEGATE, Tool, ToolContext`.
- Function-local imports inside the file at (as of HEAD) `:180`, `:316`, `:317`:
  - `from ..session import UserMessage` → `from . import UserMessage` (both sites).
  - `from ..session.vocabulary import USER_MESSAGE` → `from .vocabulary import USER_MESSAGE`.
- `from ...kernel.errors import describe_error` — no change (same depth up through `topologies/` and into `kernel/`).

Read the file IN FULL and convert every remaining `from ..session*` / `from .session*` to intra-package; every `from .tools` / `from .background` / `from .kinds` to `from ..tool_loop.*`.

**Repoint importers** (the full set, from a `grep` on this tree):

- `scripts/run_tool_agent.py:30`.
- `../substrate-ui/substrate_boundary.py:112` — the one line allowed to import substrate.
- 11 test files under `tests/`: `test_delegate_via_standing_session.py`, `test_delegate_per_call_context.py`, `test_realmodel_tool_spawn.py`, `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_delegate_per_call_child_session_name.py`, `test_tools_on_the_pattern_339.py`, `test_delegate_schema_six_fields.py`, `test_tool_args_delegate_434.py` (TWO forms — `from substrate.topologies.tool_loop import delegate as new_mod` AND `from substrate.topologies.tool_loop.delegate import DelegateArgs, make_delegate`), `test_delegate_session_child_333.py`, `test_realmodel_delegate_standing.py`.

Every `substrate.topologies.tool_loop.delegate` → `substrate.topologies.session.delegate`. Every `from ..tool_loop.delegate` / `from .delegate` inside `tool_loop/` — does not exist (confirmed: no `src/*` file outside `delegate.py` references delegate; `tool_loop/__init__.py` does not re-export it).

**DO NOT TOUCH:**
- `substrate-ui/_deprecated/classic-tree/harness/e2e_delegate_depth.py:43` — deprecated, retained per hard rule 12.
- `substrate_tools.py` function-local session imports at `:356` (`token_count.count_tokens`) and `:839` (`session.registry.SessionStatus`) — these are the residual cross-package edges Card D handles after `count_tokens` moves to a leaf util and `SessionStatus` is reached differently. Do NOT fold them to module level in this card.
- The `web/vm/signals/` JSON under substrate-ui — vocabulary DATA.
- `tool_loop/__init__.py`'s comment at line 443 ("delegate: stop its children") — prose, not an import.

## The invariant (read before the first edit)

The only module-level cross-package edge between `session` and `tool_loop` after this card runs down (session/* → tool_loop/*), never up. If any `from ..session*` or `from substrate.topologies.session*` appears at module level inside `src/substrate/topologies/tool_loop/*` after your changes, STOP and report; `substrate_tools.py`'s two function-local imports are the one documented exception and remain.

## Load-order check

Confirm `session/__init__.py` does not import `session.delegate` at module level (it doesn't today — grep returned nothing under `session/__init__.py` for `delegate`). `delegate.py` relies on `session.__init__` for `UserMessage` only in function-local imports; moving it inside the package does not reorder package load. If a circular LOAD appears, STOP and report the exact import.

## Prerequisites

- 504 closed (BLACKBOARD 2026-12-03, commit `affe7e80`): `session_registry` lives at `session/registry.py`; `delegate.py`'s current `from ..session.registry import …` already points at the folded registry.

## Context files (what you read on disk to do the work)

Read each IN FULL (not excerpts — AGENTS.md hard rule, no `offset`/`limit`):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `src/substrate/topologies/tool_loop/delegate.py`.
- `src/substrate/topologies/session/__init__.py` (confirm it does not import `delegate`; locate `UserMessage` + `vocabulary.USER_MESSAGE`).
- `src/substrate/topologies/session/vocabulary.py` (confirm `USER_MESSAGE`, `DELEGATE_SLASH_SOURCE`, `turn_replies`).
- `src/substrate/topologies/session/context_slice.py` (confirm `extract_context_slice`).
- `src/substrate/topologies/session/registry.py` (confirm `SessionEndedMidTurn`, `SessionManifest`, `SessionRegistry`).
- `src/substrate/topologies/tool_loop/tools.py` (confirm `TOOL_NAME_DELEGATE`, `Tool`, `ToolContext`).
- `../substrate-ui/substrate_boundary.py` (the two lines at `:112` and `:224`).
- Every test file listed above, so you see what the import name is used for (the repoint is path-only; test behaviour must not change).

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- `src/substrate/topologies/session/delegate.py` exists; `src/substrate/topologies/tool_loop/delegate.py` is gone.
- No module-level `from ..session*` or `from substrate.topologies.session*` import appears in any `src/substrate/topologies/tool_loop/*.py` file.
- `lint-imports` passes in substrate (2 kept, 0 broken); substrate-ui's import-boundary test passes.
- Every record on disk byte-identical.

## Artifact contract

### Files modified

- `git mv src/substrate/topologies/tool_loop/delegate.py src/substrate/topologies/session/delegate.py`.
- Its own imports (intra-package to `session/*`; `..tool_loop.tools` for `TOOL_NAME_DELEGATE`, `Tool`, `ToolContext`).
- `scripts/run_tool_agent.py` (one line).
- `../substrate-ui/substrate_boundary.py` (one import, one name in `__all__` stays as `make_delegate`).
- The 11 test files listed in Scope.

### Content assertions

- `test -f src/substrate/topologies/session/delegate.py && test ! -e src/substrate/topologies/tool_loop/delegate.py`.
- `grep -rnE 'substrate\.topologies\.tool_loop\.delegate|from \.\.tool_loop\.delegate|from \.delegate' src/ tests/ scripts/` returns nothing.
- `grep -nE 'session\.delegate' ../substrate-ui/substrate_boundary.py` finds the repointed import.
- `grep -rnE '^from \.\.session|^from substrate\.topologies\.session' src/substrate/topologies/tool_loop/` returns nothing — the module-level cross-package up-edge is gone. (Function-local imports inside `substrate_tools.py` remain and are not matched by this leading-anchor pattern.)

### Command exit codes

Run on this machine from the substrate repo root unless noted. Each must exit 0 before close.

- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest tests/test_delegate_schema_six_fields.py tests/test_delegate_session_child_333.py tests/test_delegate_per_call_context.py tests/test_delegate_per_call_child_session_name.py tests/test_delegate_reaches_an_ended_or_vanished_session.py tests/test_delegate_via_standing_session.py tests/test_tools_on_the_pattern_339.py tests/test_tool_args_delegate_434.py -q` — the delegate-specific suite (realmodel files are self-skipping).
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 2 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.
- From `../substrate-ui`: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Observation contract

The golden master is byte-identical (pure relocation; no record changes). A substrate-ui session that uses the `delegate` tool still constructs a child session, runs it to a `FinalAnswer`, and folds the answer back into the parent's `ToolResult`. `substrate_boundary.py` imports `make_delegate` from the new path; the test that pins the boundary's import set (`tests/substrate_ui_boundary_names.py` on the substrate side) stays green.

## Done criteria

`delegate.py` lives at `src/substrate/topologies/session/delegate.py`. No `src/substrate/topologies/tool_loop/*.py` imports `session.*` at module level; the two documented function-local imports inside `substrate_tools.py` are the only residue and stay for Card D. Every importer — the script, the 11 test files, and the one substrate-ui boundary line — reaches delegate at its new path. The golden master, conformance, both suites, mypy, ruff and both import contracts are green.

## Notes to the builder

- This is a Move Function refactor, not a redesign. Do not change signatures, behaviour, docstrings, or the `__all__` list. Do not rename anything. Do not reflow unrelated lines; `ruff format` will handle formatting if the file's own layout changes.
- `make_delegate`'s module path changes. If anything in `src/` uses `make_delegate.__module__` or `delegate.__name__` as a string (unlikely — grep says no), check whether a recorded manifest pins it. The golden master test is the authoritative guard.
- If `lint-imports` flags a new broken contract after your changes, STOP and report the exact contract and line — do not weaken the contract.
- If the full suite fails anywhere, read the first failure in full, diagnose the exact cause (no "flaky" — a failing test has a reason), and report it. Do not re-run to green.
- Do NOT touch `substrate_tools.py`'s function-local session imports (`:356`, `:839` in the tool_loop copy). They are the explicit residue Card D handles.
- Do NOT fold `delegate`'s function-local `UserMessage` / `USER_MESSAGE` imports out of their function bodies (keeping them where they are preserves the change-set to path-only).
- Commit exactly once: substrate first with a message of the form `session: move delegate into session/ (sprint 505, stage 12 cycle break step 3)`; substrate-ui second with `substrate: delegate moved into session/ (substrate-ui follow-on for sprint 505)`. No `Co-Authored-By` trailers; no `Generated with Claude Code` footer (project rule).

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `session/delegate.py` present; `tool_loop/delegate.py` gone; `__all__` identical.
- [ ] No module-level `from ..session*`/`from substrate.topologies.session*` import in `src/substrate/topologies/tool_loop/*.py` (grep clean per the pattern in Content assertions).
- [ ] Every importer in the Scope list points at `session.delegate`; the substrate-ui boundary line is the only line that imports substrate from substrate-ui.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; delegate-specific suite 0 failures; conformance 0 failed; mypy 0 errors; lint-imports 2 kept, 0 broken; ruff clean; substrate-ui suite 0 failures.
- [ ] Two commits (substrate + substrate-ui), no attribution footers, pushed if the supervisor says so (otherwise leave to them).

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The commit SHA in each repository.
- The grep output confirming the module-level cross-package up-edge is gone (should be empty).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not listed above, with its reason.

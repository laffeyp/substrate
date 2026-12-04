# Sprint 512 — delete the event-kind string constants; consumers compare `Struct.__name__` (stage 12, wave C-2)

```yaml
---
id: 512
status: closed-partial
phase: substrate-refactor-record (sequence stage 12 — module organization, wave C-2)
pass_kind: architecture
depends_on: [511]
plan: SEQUENCE :247 ("the event-kind constant tables, their matching tests and the grep gate go once the conversions leave them unused"); design r4 §"String constants and their tests" lines 285–292; BLACKBOARD 2026-12-03 ("the EVENT-KIND string constants SESSION_STARTED=\"SessionStarted\" etc. + tool_loop/kinds.py; the e[\"kind\"]==CONST record-reading consumers across ~14 files use the Struct class name; retire test_kind_constants_match_structs_107") + 2026-12-04 (prerequisite sprint 511 closed)
cross_repo: substrate only (`substrate_boundary.py` reads `LEGACY_SESSION_KINDS` and `TURN_END_KINDS` as names; those names stay as frozensets; the boundary line unchanged)
hard_rule_6_exception: YES — logged below. Scope exceeds ≤2 files / one concept because the event-kind string-constant workaround cannot be half-removed: the moment a constant is deleted, every remaining consumer breaks at import. One atomic card closes the workaround and every consumer at once. Same precedent as card 495 (builder removal) and card 500 (atomic kernel merge).
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the change touches.

## Why this card is hard-rule-6 exception

Sprint 511 moved the 22 session event Structs into `session/structs.py` — a true leaf. Every session leaf module can now `from .structs import <StructName>` without triggering `session/__init__.py`'s circular load. The historical workaround — compare event kinds against string constants defined in a leaf vocabulary module, guarded by a parity test — is no longer needed. Design r4 (lines 285–292): "the event-kind constant tables, the matching tests and the grep gate have nothing to protect, and they go." SEQUENCE :247 names wave C-2 as part of stage 12's module reorganization.

The contract phase of Parallel Change here is atomic: deleting `USER_MESSAGE = "UserMessage"` while any consumer still imports `from .vocabulary import USER_MESSAGE` raises `ImportError` at startup. Chunked rollout is not available for the DELETE step. The MIGRATE step (switch `e.kind == USER_MESSAGE` to `e.kind == UserMessage.__name__`) is incremental in principle but the migrated consumer's import of the kind constant is retained until the atomic delete. Running MIGRATE and DELETE in separate sprints just defers the atomicity by one sprint and doubles the diff review.

Hard-rule-6 exception is logged in `process/WORKING_AGREEMENT.md`'s Hand-author log (append one line; do not edit prior entries). The pattern matches card 495's and card 500's atomic exceptions.

## Scope

**The 23 session event-kind string constants to DELETE from `src/substrate/topologies/session/vocabulary.py`** (lines 79–125 at HEAD; verify by grepping `^[A-Z_]+ = "[A-Z][a-zA-Z]+"$` against the file):

`SESSION_STARTED = "SessionStarted"`, `USER_MESSAGE = "UserMessage"`, `MODEL_REPLY = "ModelReply"`, `PARK = "Park"`, `SESSION_ENDED = "SessionEnded"`, `SESSION_END_REQUESTED = "SessionEndRequested"`, `TRANSCRIPT_COMPACTED = "TranscriptCompacted"`, `SESSION_WARNING = "SessionWarning"`, `BACKGROUND_TASK_ENDED = "BackgroundTaskEnded"`, `INTERRUPT_REQUESTED = "InterruptRequested"`, `SESSION_CHANGED = "SessionChanged"`, `HARNESS_TOOL_CALL = "HarnessToolCall"`, `HARNESS_TOOL_RESULT = "HarnessToolResult"`, `MODEL_THINKING = "ModelThinking"`, `FILE_WRITTEN = "FileWritten"`, `PROMPT_FRAGMENT = "PromptFragment"`, `PROMPT_COMPOSED = "PromptComposed"`, `RETURNED = "Returned"`, `LANGUAGE_PROFILE = "LanguageProfile"`, `LANGUAGE_DRIFT = "LanguageDrift"`, `TOPOLOGY_RUN_STARTED = "TopologyRunStarted"`, `TOPOLOGY_RUN_ENDED = "TopologyRunEnded"`, `REPORT_WRITTEN = "ReportWritten"`.

Each equals `<SessionEventStruct>.__name__` for a Struct that now lives in `session/structs.py`. Remove each from `vocabulary.py` AND from its `__all__` list.

**The 4 tool_loop event-kind string constants to DELETE from `src/substrate/topologies/tool_loop/kinds.py`**: `TOOL_CALL = "ToolCall"`, `TOOL_RESULT = "ToolResult"`, `FINAL_ANSWER = "FinalAnswer"`, `TOOL_PROGRESS = "ToolProgress"`. Each equals `<ToolLoopStruct>.__name__` for a Struct in `tool_loop/__init__.py` (lines 96–119). Remove each constant. **Do NOT touch `ToolCallOrigin`** — it is a `StrEnum` of values (`"reply"`, `"mcp"`), not a kind-constant workaround, and stays as it is. The `kinds.py` module file itself stays; after this card it contains only `ToolCallOrigin` and its imports.

**The three frozensets in `session/vocabulary.py` that reference these constants STAY as public names but their contents are derived from Struct `__name__`s**:

- `SESSION_KINDS: frozenset[str] = frozenset({c.__name__ for c in (SessionStarted, UserMessage, ..., TopologyRunEnded)})` — the 23 session event Structs.
- `TURN_END_KINDS: Final[frozenset[str]] = frozenset({Returned.__name__, Park.__name__})`.
- `LEGACY_SESSION_KINDS: Final[frozenset[str]] = frozenset({Park.__name__, FinalAnswer.__name__})`.

`vocabulary.py` therefore gains a new `from .structs import <23 Struct names>` and `from ..tool_loop import FinalAnswer` at the top. Verify the load order: `structs.py` imports `Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession` from `.vocabulary`; those five names MUST be defined in `vocabulary.py` ABOVE the new `from .structs import` line so the cycle completes. Read `vocabulary.py` carefully and place the `from .structs import` block AFTER the five names' definitions, BEFORE the three frozenset definitions. If the five vocabulary names are not all defined before the `from .structs import` line you place, STOP and report.

**Consumer migration (~44 files; sites may exceed 60 — verify by running the grep in Context files)**:

Every consumer that imports a deleted constant updates its import to pull the Struct from `session.structs` or `tool_loop`, and every `== <CONST>` becomes `== <StructName>.__name__`. Pattern:

```python
# before
from .vocabulary import USER_MESSAGE, SESSION_STARTED, MODEL_REPLY
...
if e["kind"] == USER_MESSAGE: ...

# after
from .structs import UserMessage, SessionStarted, ModelReply
...
if e["kind"] == UserMessage.__name__: ...
```

For tool_loop constants:

```python
# before
from .kinds import TOOL_CALL, TOOL_RESULT, FINAL_ANSWER
if kind == FINAL_ANSWER: ...

# after
from . import FinalAnswer
from .. import ...  # or similar for the other modules
# alternatively: from substrate.topologies.tool_loop import FinalAnswer, ToolCall, ToolResult
if kind == FinalAnswer.__name__: ...
```

Pick the import path that keeps the file's existing style (if the file already imports from `..tool_loop`, continue in that form).

**Consumer files to update** (from the grep in Context files, ~44 files; the authoritative inventory is the live grep, which this card's list may undercount):

Under `src/substrate/topologies/`:
- `session/` — `__init__.py`, `ci.py`, `config.py`, `context_slice.py`, `delegate.py`, `handoff.py`, `language_lines.py`, `language_producer.py`, `language_view.py`, `record.py`, `registry.py`, `session_prompt_producer.py`, `transcript.py`, `turn.py`, `views.py`.
- `tool_loop/` — `agency.py`, `kinds.py` (the delete site itself), `substrate_tools.py`.
- `runs/` — `hold.py`.

Under `src/` top level: `app.py` (imports `FINAL_ANSWER, TOOL_CALL, TOOL_RESULT` from `tool_loop.kinds` — repoint to the Struct classes OR to `__name__`-derived strings; keep the public re-export semantic).

Under `scripts/`: `gen_parked_session_record.py`.

Under `tests/`: all files the grep returned — `test_append_at_rest_k340.py`, `test_bundles_stack_271.py`, `test_ci_session_declaration_465.py`, `test_harness_tool_calls_282.py`, `test_language_producer_310.py`, `test_language_view_313.py`, `test_language_vocabulary_309.py`, `test_parked_session_resumes_under_converted_session.py`, `test_realmodel_tool_comprehension.py`, `test_run_vocabulary_327.py`, `test_session_prompt_vocabulary_v02.py`, `test_session_record_turns.py`, `test_session_registry_core.py`, `test_session_vocabulary_constants.py`, `test_termination_set_once_453.py`, `test_transcript_final_once_116.py`, `test_turn_failure_state_101.py`, `test_turn_state_advance.py`, and the support/boundary pins: `support/delegate_pre_seam_434.py`, `support/substrate_tools_pre_seam_436.py`, `substrate_ui_boundary_names.py` (its `("substrate.topologies.session.vocabulary", "USER_MESSAGE")`-style tuples for the 23+4 deleted constants are removed from the list; the `LEGACY_SESSION_KINDS` and `TURN_END_KINDS` tuples STAY — those names are not deleted).

Under `tests/golden/parked_session.record/events-000001.open.jsonl`: this is a record fixture, byte-identical data not Python code. DO NOT EDIT. If a grep hit is only inside this file, it is a recorded wire string (`"SessionStarted"` on an actual event envelope); the kind on the wire stays `"SessionStarted"` because that is still `SessionStarted.__name__`. Golden master byte-identical holds.

**Retire the parity test** by repurposing its body, not deleting its file. Edit `tests/test_kind_constants_match_structs_107.py` in place:

- Rename the test functions to describe what they now check: that `SESSION_KINDS` enumerates exactly the session event Structs' class names, and that `TURN_END_KINDS` and `LEGACY_SESSION_KINDS` match the expected Structs.
- Remove every reference to the deleted string constants (`SESSION_STARTED`, `USER_MESSAGE`, etc.) and the deleted `TOOL_CALL`, `TOOL_RESULT`, `FINAL_ANSWER`, `TOOL_PROGRESS`.
- The test's module-level docstring explains the retirement: wave C-2 removed the constants; this file now guards the frozenset's completeness against the Struct set instead.
- Keep the file name (`test_kind_constants_match_structs_107.py`) as audit trail; a renamed file would hide the history.

**`vocabulary.py`'s `__all__` list** keeps `SESSION_KINDS`, `TURN_END_KINDS`, `LEGACY_SESSION_KINDS`, `is_session_kind`, and every name NOT deleted by this card. Remove exactly the 23 session kind constants from `__all__` and no other name.

**`vocabulary.py`'s `is_session_kind(kind: str) -> bool`** (around line 574) keeps its body `return kind in SESSION_KINDS` — unchanged, because SESSION_KINDS still exists and still contains the same strings.

**`vocabulary.py`'s header comments or the docstring on `kinds.py`** that explain why the constants exist as a cycle-avoidance workaround: UPDATE them to say the workaround is retired (sprint 512 / wave C-2); the cycle is gone; event-kind comparisons use `Struct.__name__`. Do not delete the comment entirely — keep the history as a one-line note (`# Wave C-2 (sprint 512) retired the string-constant workaround; kinds compare against Struct.__name__.`).

**DO NOT TOUCH:**
- `session/structs.py` — sprint 511 placed the Structs there. No edit needed.
- `tool_loop/__init__.py` — the Structs `ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress` already live here. No edit.
- `tool_loop/kinds.py`'s `ToolCallOrigin` enum — it stays.
- Any byte-identical record under `tests/golden/*/` — these are data fixtures.
- The `SessionProducerKind` / `SessionTriggerId` closed enums in `vocabulary.py` — these are different (they pin PRODUCER-kind and TRIGGER-id names, not event-kind names). They stay.
- Any name OUTSIDE the lists above. If a grep hit is on a constant you do not recognize, STOP and report; this card lists every constant whose deletion is in scope.

## The invariant (read before the first edit)

After your changes:
- `grep -cE '^[A-Z_]+ = "[A-Z][a-zA-Z]+"$' src/substrate/topologies/session/vocabulary.py` returns 0 for event-kind constants. (The `SessionProducerKind` / `SessionTriggerId` enums are `class X(StrEnum)` definitions, not string-constant assignments, and will not match.)
- `grep -nE '^TOOL_CALL|^TOOL_RESULT|^FINAL_ANSWER|^TOOL_PROGRESS' src/substrate/topologies/tool_loop/kinds.py` returns nothing.
- `grep -rnE 'from \.(vocabulary|kinds) import.*(SESSION_STARTED|USER_MESSAGE|MODEL_REPLY|PARK|SESSION_ENDED|SESSION_END_REQUESTED|TRANSCRIPT_COMPACTED|SESSION_WARNING|BACKGROUND_TASK_ENDED|INTERRUPT_REQUESTED|SESSION_CHANGED|HARNESS_TOOL_CALL|HARNESS_TOOL_RESULT|MODEL_THINKING|FILE_WRITTEN|PROMPT_FRAGMENT|PROMPT_COMPOSED|RETURNED|LANGUAGE_PROFILE|LANGUAGE_DRIFT|TOPOLOGY_RUN_STARTED|TOPOLOGY_RUN_ENDED|REPORT_WRITTEN|TOOL_CALL|TOOL_RESULT|FINAL_ANSWER|TOOL_PROGRESS)' src/ tests/ scripts/` returns nothing.
- `SESSION_KINDS` is still a `frozenset[str]` with exactly the same 23 strings it holds today; `TURN_END_KINDS` is still `frozenset({"Returned", "Park"})`; `LEGACY_SESSION_KINDS` is still `frozenset({"Park", "FinalAnswer"})`. The sets are byte-identical in content; their derivation is now from `Struct.__name__`.
- `.venv/bin/python -c "from substrate.topologies.session.vocabulary import SESSION_KINDS, TURN_END_KINDS, LEGACY_SESSION_KINDS; assert SESSION_KINDS == frozenset({'SessionStarted', 'UserMessage', 'ModelReply', 'Park', 'Returned', 'SessionEnded', 'SessionEndRequested', 'TranscriptCompacted', 'SessionWarning', 'PromptFragment', 'PromptComposed', 'BackgroundTaskEnded', 'InterruptRequested', 'SessionChanged', 'HarnessToolCall', 'HarnessToolResult', 'FileWritten', 'ModelThinking', 'LanguageProfile', 'LanguageDrift', 'TopologyRunStarted', 'TopologyRunEnded', 'ReportWritten'}); assert TURN_END_KINDS == frozenset({'Returned', 'Park'}); assert LEGACY_SESSION_KINDS == frozenset({'Park', 'FinalAnswer'}); print('kinds ok')"` prints `kinds ok`.
- `lint-imports` passes (3 kept, 0 broken).
- Every record on disk byte-identical. (Wire kinds are already Struct class names; renaming the constants in Python changes no wire bytes.)
- `test_kind_constants_match_structs_107.py` compiles and runs; its new body asserts SESSION_KINDS enumerates the Structs; it does NOT reference any deleted constant.

If any of these fail, STOP and report.

## Prerequisites

- 511 closed (BLACKBOARD 2026-12-04, substrate commit `ed9e5ed7`): the 22 session event Structs live in `session/structs.py`; every `substrate.topologies.session.<StructName>` import still resolves via re-export; `__module__` of each Struct is `substrate.topologies.session.structs`.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule). For the ~44 consumer files, read their ENTIRE body to see every use of the deleted constants, not only the `import` and `==` lines.

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md` — the Hand-author log is where you append the hard-rule-6 exception line.
- `src/substrate/topologies/session/structs.py` — confirm the 22 Struct classes and their re-exports.
- `src/substrate/topologies/session/vocabulary.py` — the deletion site; the three frozensets; the `is_session_kind` function; the `__all__` list.
- `src/substrate/topologies/tool_loop/kinds.py` — the other deletion site; confirm `ToolCallOrigin` stays.
- `src/substrate/topologies/tool_loop/__init__.py` — confirm `ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress` Struct classes live here.
- `tests/test_kind_constants_match_structs_107.py` — the retirement site.
- Every consumer file listed in Scope. If your grep finds a hit the Scope list omits, add it.
- The live grep inventories:
  - `grep -rlnE 'SESSION_STARTED|USER_MESSAGE|MODEL_REPLY|SESSION_ENDED|RETURNED|TOPOLOGY_RUN_ENDED|BACKGROUND_TASK_ENDED|MODEL_THINKING|FILE_WRITTEN|PROMPT_COMPOSED|PROMPT_FRAGMENT|SESSION_CHANGED|SESSION_WARNING|INTERRUPT_REQUESTED|SESSION_END_REQUESTED|HARNESS_TOOL_CALL|HARNESS_TOOL_RESULT|TRANSCRIPT_COMPACTED|LANGUAGE_PROFILE|LANGUAGE_DRIFT|TOPOLOGY_RUN_STARTED|REPORT_WRITTEN|TOOL_CALL|TOOL_RESULT|FINAL_ANSWER|TOOL_PROGRESS|PARK' src/ tests/ scripts/`.
  - The same pattern on `../substrate-ui/` (confirm no substrate-ui Python file imports a deleted constant; if it does, this card's cross_repo claim is wrong — STOP and report).

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- 23 session kind constants gone from `vocabulary.py`; 4 tool_loop kind constants gone from `kinds.py`; `vocabulary.py`'s `__all__` loses the 23 names (and no other).
- `SESSION_KINDS`, `TURN_END_KINDS`, `LEGACY_SESSION_KINDS` keep their exact string contents; derivation changed.
- Every consumer of a deleted constant imports the corresponding Struct and compares against `.__name__`.
- `test_kind_constants_match_structs_107.py` has a body that references no deleted constant and asserts the frozensets enumerate the correct Struct names.
- `lint-imports` passes (3 kept, 0 broken).
- Every record on disk byte-identical.
- Hand-author log in `process/WORKING_AGREEMENT.md` has one new dated line naming this card as a hard-rule-6 atomic exception.

## Artifact contract

### Files modified

- `src/substrate/topologies/session/vocabulary.py` — 23 constants deleted; `__all__` trimmed; 3 frozenset derivations changed to use `Struct.__name__`; new `from .structs import` block.
- `src/substrate/topologies/tool_loop/kinds.py` — 4 constants deleted; `ToolCallOrigin` and imports stay.
- `src/substrate/app.py` — repoints `FINAL_ANSWER/TOOL_CALL/TOOL_RESULT` usage.
- ~44 consumer files (session leaves, tool_loop leaves, runs, scripts, tests, support, boundary names).
- `tests/test_kind_constants_match_structs_107.py` — body repurposed; file name unchanged.
- `process/WORKING_AGREEMENT.md` — Hand-author log gains one entry.

### Content assertions

- `grep -c '^[A-Z_][A-Z_]* = "[A-Z][a-zA-Z]*"$' src/substrate/topologies/session/vocabulary.py` returns 0.
- `grep -cE '^TOOL_CALL|^TOOL_RESULT|^FINAL_ANSWER|^TOOL_PROGRESS' src/substrate/topologies/tool_loop/kinds.py` returns 0.
- `grep -rnE '(SESSION_STARTED|USER_MESSAGE|MODEL_REPLY|PARK|SESSION_ENDED|SESSION_END_REQUESTED|TRANSCRIPT_COMPACTED|SESSION_WARNING|BACKGROUND_TASK_ENDED|INTERRUPT_REQUESTED|SESSION_CHANGED|HARNESS_TOOL_CALL|HARNESS_TOOL_RESULT|MODEL_THINKING|FILE_WRITTEN|PROMPT_FRAGMENT|PROMPT_COMPOSED|RETURNED|LANGUAGE_PROFILE|LANGUAGE_DRIFT|TOPOLOGY_RUN_STARTED|TOPOLOGY_RUN_ENDED|REPORT_WRITTEN|TOOL_CALL|TOOL_RESULT|FINAL_ANSWER|TOOL_PROGRESS)' src/substrate/ tests/ scripts/` returns ONLY matches inside `tests/golden/*/events-*.jsonl` (record fixtures — strings on the wire) and inside this card's path or BLACKBOARD prose; zero matches in any `.py` file.
- `grep -n 'hard_rule_6_exception\|wave C-2\|sprint 512' process/WORKING_AGREEMENT.md` finds the new Hand-author log entry.

### Command exit codes

Run on this machine from the substrate worktree root. Each must exit 0 before close.

- `.venv/bin/python -c "from substrate.topologies.session.vocabulary import SESSION_KINDS, TURN_END_KINDS, LEGACY_SESSION_KINDS; assert len(SESSION_KINDS) == 23; assert 'SessionStarted' in SESSION_KINDS; assert TURN_END_KINDS == frozenset({'Returned', 'Park'}); assert LEGACY_SESSION_KINDS == frozenset({'Park', 'FinalAnswer'}); print('kinds ok', len(SESSION_KINDS))"` — prints `kinds ok 23`.
- `.venv/bin/python -m pytest tests/test_kind_constants_match_structs_107.py -q` — passes with the repurposed body.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 3 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.

## Observation contract

The golden master is byte-identical: wire kinds are and remain Struct class names (`"SessionStarted"` on a record is `SessionStarted.__name__`). Every consumer that compared `e["kind"] == USER_MESSAGE` now compares `e["kind"] == UserMessage.__name__`, which evaluates to the same bytes. A session run writes the same records; a replay reads the same records; conformance passes.

## Done criteria

The 23 session event-kind string constants and the 4 tool_loop ones are gone from the source tree; every consumer of those constants imports the Struct and compares `.__name__`; `SESSION_KINDS`, `TURN_END_KINDS`, `LEGACY_SESSION_KINDS` keep their exact contents derived from Struct names; the parity test's body is repurposed as a frozenset-vs-Structs check; the Hand-author log records this card's atomic exception; golden master, conformance, both suites, mypy, ruff and all three import contracts are green.

## Notes to the builder

- Read every consumer file in full before editing. A grep `e["kind"] ==` tells you WHERE to edit; the full file tells you what the surrounding code does, which affects whether a one-line replacement suffices or a wider edit is needed.
- When you add `from .structs import X, Y, Z` to a leaf session module, put it with the existing `from .vocabulary import ...` imports; keep the file's import order.
- When a leaf session module imports from `..tool_loop` (for `FinalAnswer` or similar), check it has no other `from ..tool_loop` import that you can merge with. Do not create two imports from the same module.
- `vocabulary.py`'s new `from .structs import <23 names>` goes AFTER the five definitions `Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession` that `structs.py` imports from vocabulary. If you place it earlier, the cycle breaks at module-load time and an ImportError appears.
- If a consumer file's history comment refers to "the event-kind constants" or "sprint 107" or "the parity test", update the comment briefly to say wave C-2 retired that mechanism; do not delete the comment entirely.
- Do NOT touch `tests/golden/*/events-*.jsonl` or any record fixture. These are DATA, not code.
- Do NOT touch `SessionProducerKind` or `SessionTriggerId` (the closed enums added by sprint 498). They pin PRODUCER-kind and TRIGGER-id names, not event-kind names, and sprint 498 already closed that work.
- Do NOT touch `ToolCallOrigin` in `tool_loop/kinds.py` — it is an enum of values, not a kind-constant workaround.
- If `lint-imports` reports a broken contract, STOP and name the broken edge. The imports you add (`from .structs import ...` in vocabulary.py; `from ..structs import ...` or `from .structs import ...` in session leaves) are same-package or intra-topologies-session, which does not cross any contract boundary.
- If `mypy` reports an error about a missing attribute (`ToolCall.__name__`, etc.), the Struct is not imported where it is being compared. Add the import.
- Append ONE line to `process/WORKING_AGREEMENT.md`'s Hand-author log naming this card, the atomic exception reason (event-kind constants cannot be half-removed), the three files most changed by file count (likely `vocabulary.py`, `kinds.py`, and one of the session leaves), and today's date. Format matches existing entries.
- Commit exactly once in the substrate worktree with message form `session: wave C-2 — delete event-kind string constants; consumers compare Struct.__name__ (sprint 512)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] 23 session + 4 tool_loop event-kind string constants gone from the source tree.
- [ ] `SESSION_KINDS`, `TURN_END_KINDS`, `LEGACY_SESSION_KINDS` keep their exact contents (23, 2, 2 members respectively).
- [ ] Every consumer imports the Struct and compares `.__name__`.
- [ ] Parity test's body is repurposed and passes.
- [ ] Hand-author log has one new entry naming this card.
- [ ] Golden master byte-identical.
- [ ] Full non-realmodel substrate suite 0 failures; conformance 0 failed; mypy 0 errors; `lint-imports` 3 kept, 0 broken; ruff clean.
- [ ] One commit (substrate only), no attribution footer, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The substrate commit SHA.
- The three invariant grep outputs (each should report 0 or empty).
- The one-liner `kinds ok 23` output.
- The pass/fail tally from every command in Command exit codes.
- The exact count of files touched (expected ~44 to ~50).
- Any consumer the Scope list omitted that the live grep surfaced, with the reason you treated it as in-scope.

# Sprint 513 — delete the event-kind string constants, paired across both repos (stage 12, wave C-2; supersedes 512)

```yaml
---
id: 513
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, wave C-2)
pass_kind: architecture
depends_on: [511]
supersedes: sprint-512-delete-event-kind-string-constants.md (closed-partial; its `cross_repo: substrate only` was wrong — substrate-ui's `substrate_boundary.py` imports two of the deleted constants, and the card's own "STOP if cross_repo is wrong" rule triggered the worker)
plan: SEQUENCE :247 ("the event-kind constant tables, their matching tests and the grep gate go once the conversions leave them unused"); design r4 §"String constants and their tests" lines 285–292; BLACKBOARD 2026-12-03 + 2026-12-04 wave C-2
cross_repo: substrate + substrate-ui (confirmed by live grep: substrate_boundary.py:92,100 imports FILE_WRITTEN and TOPOLOGY_RUN_STARTED from substrate.topologies.session.vocabulary; ../substrate-ui/scripts/gen_kinds.py:51,83 uses them through the boundary)
hard_rule_6_exception: YES — same precedent as cards 495 and 500. The event-kind string-constant workaround cannot be half-removed: the moment a constant is deleted, every remaining consumer breaks at import. One atomic card closes the workaround everywhere at once.
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given.

## What this card knows that its predecessor didn't

Sprint 512 (closed-partial) declared `cross_repo: substrate only`. The worker's cold grep across `../substrate-ui/` found two consumers the card missed and stopped per the card's own "STOP if cross_repo claim is wrong" rule. This card is the paired-repo rewrite with the additions the live grep surfaced:

1. **`../substrate-ui/substrate_boundary.py` imports two deleted constants directly.** Lines 92 and 100 read `FILE_WRITTEN, TOPOLOGY_RUN_STARTED` from `substrate.topologies.session.vocabulary`. Lines 158 and 194 re-export them in the boundary's `__all__`. `../substrate-ui/scripts/gen_kinds.py:51,80,83,85` reads them through the boundary and calls `kinds.add(STR)` on each.
2. **`src/substrate/cli.py` uses four of them via `app.*`.** Lines 1039–1050 compare `kind == app.MODEL_REPLY`, `kind == app.FINAL_ANSWER`, `kind == app.TOOL_CALL`, `kind == app.TOOL_RESULT`. `src/substrate/app.py:33,47` re-exports those four from `tool_loop/kinds.py` and `session/vocabulary.py`.
3. **`src/substrate/topologies/session/transcript.py` has `_KIND_*` aliases** (lines 46–58, 96–98) that `import X as _KIND_X` and `_KIND_TOOL_CALL = TOOL_CALL` etc., used at 12 sites inside the file (lines 221, 281, 285, 366, 377, 385, 387, 391, 409). The call sites stay; only the import-and-alias block changes.
4. **The card's consumer list had false positives.** Sprint 512's grep used substring matches and caught enum members (`PromptSource.USER_MESSAGE`), `_KIND_*` aliases, and strings inside docstrings. The live grep is authoritative; this card's list is a starting point, not a closed set.

## Scope

### substrate side

**Delete the 23 session event-kind string constants from `src/substrate/topologies/session/vocabulary.py`** (lines 79–125 at HEAD):

`SESSION_STARTED`, `USER_MESSAGE`, `MODEL_REPLY`, `PARK`, `SESSION_ENDED`, `SESSION_END_REQUESTED`, `TRANSCRIPT_COMPACTED`, `SESSION_WARNING`, `BACKGROUND_TASK_ENDED`, `INTERRUPT_REQUESTED`, `SESSION_CHANGED`, `HARNESS_TOOL_CALL`, `HARNESS_TOOL_RESULT`, `MODEL_THINKING`, `FILE_WRITTEN`, `PROMPT_FRAGMENT`, `PROMPT_COMPOSED`, `RETURNED`, `LANGUAGE_PROFILE`, `LANGUAGE_DRIFT`, `TOPOLOGY_RUN_STARTED`, `TOPOLOGY_RUN_ENDED`, `REPORT_WRITTEN`.

Each equals its Struct's `__name__`. Also remove each from `vocabulary.py`'s `__all__`.

**Delete the 4 tool_loop event-kind string constants from `src/substrate/topologies/tool_loop/kinds.py`**: `TOOL_CALL`, `TOOL_RESULT`, `FINAL_ANSWER`, `TOOL_PROGRESS`. Keep `ToolCallOrigin` (unrelated enum). `kinds.py` after this card holds only `ToolCallOrigin` plus its stdlib imports.

**Keep the three frozensets** in `vocabulary.py` with exact string contents, derivation changes:

- `SESSION_KINDS: frozenset[str] = frozenset({c.__name__ for c in (SessionStarted, UserMessage, ModelReply, Park, Returned, SessionEnded, SessionEndRequested, TranscriptCompacted, SessionWarning, PromptFragment, PromptComposed, BackgroundTaskEnded, InterruptRequested, SessionChanged, HarnessToolCall, HarnessToolResult, FileWritten, ModelThinking, LanguageProfile, LanguageDrift, TopologyRunStarted, TopologyRunEnded, ReportWritten)})` — same 23 strings.
- `TURN_END_KINDS: Final[frozenset[str]] = frozenset({Returned.__name__, Park.__name__})` — same two.
- `LEGACY_SESSION_KINDS: Final[frozenset[str]] = frozenset({Park.__name__, FinalAnswer.__name__})` — same two.

**Load-order constraint in `vocabulary.py`**: place the new `from .structs import <23 names>` block AFTER the five definitions `Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession` (which `structs.py` imports from vocabulary). `FinalAnswer` imports `from ..tool_loop import FinalAnswer` — also after the five. `vocabulary.py`'s module-load order was audited by the sprint 512 worker; keep it.

**Consumer migration** (the live grep is authoritative; this list is a starting point):

- `src/substrate/topologies/session/` leaves: `__init__.py`, `ci.py`, `config.py`, `context_slice.py`, `delegate.py`, `handoff.py`, `language_lines.py`, `language_producer.py`, `language_view.py`, `record.py`, `registry.py`, `session_prompt_producer.py`, `transcript.py` (the `_KIND_*` aliases — change each definition to `<Struct>.__name__`; call sites at lines 221, 281, 285, 366, 377, 385, 387, 391, 409 stay), `turn.py`, `views.py`.
- `src/substrate/topologies/tool_loop/` leaves: `agency.py`, `substrate_tools.py`.
- `src/substrate/topologies/runs/hold.py`.
- `src/substrate/app.py`: the four lines `from .topologies.*.vocabulary import MODEL_REPLY` and `from .topologies.tool_loop.kinds import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT` go. Replace with `from .topologies.session import ModelReply` (if not already imported) and `from .topologies.tool_loop import FinalAnswer, ToolCall, ToolResult`; add module-level `MODEL_REPLY = ModelReply.__name__`, `FINAL_ANSWER = FinalAnswer.__name__`, `TOOL_CALL = ToolCall.__name__`, `TOOL_RESULT = ToolResult.__name__`. The four entries in `app.__all__` stay (`FINAL_ANSWER`, `MODEL_REPLY`, `TOOL_CALL`, `TOOL_RESULT`) so `cli.py:1039-1050` continues to read `app.MODEL_REPLY` etc. unchanged.
- `src/substrate/cli.py`: no edit needed (reads `app.MODEL_REPLY` etc.; those stay valid).
- `scripts/gen_parked_session_record.py` — live-grep it; if no real import of a deleted constant, leave it.
- Tests (live-grep authoritative): `test_bundles_stack_271.py`, `test_harness_tool_calls_282.py`, `test_language_producer_310.py`, `test_language_view_313.py`, `test_language_vocabulary_309.py`, `test_parked_session_resumes_under_converted_session.py`, `test_run_vocabulary_327.py`, `test_session_prompt_vocabulary_v02.py`, `test_session_record_turns.py`, `test_session_registry_core.py`, `test_session_vocabulary_constants.py`, `test_termination_set_once_453.py`, `test_turn_failure_state_101.py`, `test_turn_state_advance.py`, `support/delegate_pre_seam_434.py`, `support/substrate_tools_pre_seam_436.py`. If a test file's only hit is on a different identifier (e.g. `t._KIND_USER_MESSAGE`, `PromptSource.USER_MESSAGE`), it is NOT a consumer and stays unchanged — the worker-flagged false positives from sprint 512 confirm this.

**Update `tests/substrate_ui_boundary_names.py`**:

- REMOVE two tuples: `("substrate.topologies.session.vocabulary", "FILE_WRITTEN")` (line 101) and `("substrate.topologies.session.vocabulary", "TOPOLOGY_RUN_STARTED")` (line 109).
- ADD one tuple: `("substrate.topologies.session", "TopologyRunStarted")`. Place it alphabetically among the `substrate.topologies.session` entries (near line 85 beside `TopologyRunEnded`, if present, or between `TopologyRunStarted`'s alphabetical neighbors). `FileWritten` is ALREADY in the list at line 77; do NOT add a duplicate.

**Update `tests/test_substrate_ui_boundary_contract.py`** (lines 45–50):

- `assert len(BOUNDARY_NAMES) == 104` → `assert len(BOUNDARY_NAMES) == 103`.
- `assert len(set(BOUNDARY_NAMES)) == 104` → `assert len(set(BOUNDARY_NAMES)) == 103`.
- `assert len({path for path, _ in BOUNDARY_NAMES}) == 31` → stays `== 31` (vocabulary still has 11 other entries; session still has its other entries; path count unchanged).
- Update the docstring on `test_boundary_list_is_the_expected_shape` from "104 distinct names across 31 substrate paths" to "103 distinct names across 31 substrate paths".

**Repurpose `tests/test_kind_constants_match_structs_107.py`** in place:

- Rename the test functions to describe the frozensets-vs-Structs check.
- Remove every reference to the deleted string constants.
- New body: assert `SESSION_KINDS == frozenset({c.__name__ for c in (SessionStarted, UserMessage, ..., TopologyRunEnded)})` plus `TURN_END_KINDS` and `LEGACY_SESSION_KINDS`.
- Keep the file name as audit trail.

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log** naming this card, the hard-rule-6 reason (event-kind constants cannot be half-removed), the three files most touched, and today's date. Match the format of the existing entry in the log.

### substrate-ui side

**`../substrate-ui/substrate_boundary.py`**:

- Change the imports at lines 92 and 100. Currently they take `FILE_WRITTEN, TOPOLOGY_RUN_STARTED` from `substrate.topologies.session.vocabulary`. Replace with imports of the Struct classes from `substrate.topologies.session`: add `TopologyRunStarted` to the existing `from substrate.topologies.session import (..., FileWritten, ...)` block (verify `FileWritten` is already imported — the BOUNDARY_NAMES pin at line 77 confirms it).
- Immediately below the import block, define `FILE_WRITTEN: Final[str] = FileWritten.__name__` and `TOPOLOGY_RUN_STARTED: Final[str] = TopologyRunStarted.__name__`. Use `Final[str]` to match the file's existing typing style (verify by reading the file).
- `__all__` entries for `FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED` (lines 158 and 194) STAY unchanged.
- ADD `TopologyRunStarted` to the boundary's `__all__` (alphabetical place) so it is visible to downstream users through `substrate_boundary`.

**`../substrate-ui/scripts/gen_kinds.py`**: no edit needed. It reads `FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED` from `substrate_boundary` and those names still exist, with the same string values.

**Other substrate-ui files**: live-grep for any OTHER file that imports a deleted substrate kind constant. The worker's sprint 512 grep found none beyond the boundary; confirm independently. If a new consumer appears, STOP and report — the two above are the only ones this card foresees.

### DO NOT TOUCH

- `src/substrate/topologies/session/structs.py` — sprint 511 placed the Structs there.
- `tool_loop/__init__.py`'s Struct classes `ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress`.
- `tool_loop/kinds.py`'s `ToolCallOrigin` enum.
- `SessionProducerKind` and `SessionTriggerId` closed enums in `session/vocabulary.py`.
- Record fixtures under `tests/golden/*/events-*.jsonl` — wire data; kinds are already Struct class names.
- `../substrate-ui/_deprecated/`.
- Any `web/vm/signals/*.json` on the substrate-ui side — signal vocabulary records; these are data.
- Enum member references like `PromptSource.USER_MESSAGE`, `ParkReason.FINAL_ANSWER`, `SessionProducerKind.SESSION_STARTED` — different enums, stay as they are.

## The invariant (read before the first edit)

After your changes:

- `grep -cE '^[A-Z_][A-Z_]* = "[A-Z][a-zA-Z]*"$' src/substrate/topologies/session/vocabulary.py` returns 0.
- `grep -cE '^TOOL_CALL|^TOOL_RESULT|^FINAL_ANSWER|^TOOL_PROGRESS' src/substrate/topologies/tool_loop/kinds.py` returns 0.
- `grep -rnE 'from \.(vocabulary|kinds) import.*(SESSION_STARTED|USER_MESSAGE|MODEL_REPLY|PARK|SESSION_ENDED|SESSION_END_REQUESTED|TRANSCRIPT_COMPACTED|SESSION_WARNING|BACKGROUND_TASK_ENDED|INTERRUPT_REQUESTED|SESSION_CHANGED|HARNESS_TOOL_CALL|HARNESS_TOOL_RESULT|MODEL_THINKING|FILE_WRITTEN|PROMPT_FRAGMENT|PROMPT_COMPOSED|RETURNED|LANGUAGE_PROFILE|LANGUAGE_DRIFT|TOPOLOGY_RUN_STARTED|TOPOLOGY_RUN_ENDED|REPORT_WRITTEN|TOOL_CALL|TOOL_RESULT|FINAL_ANSWER|TOOL_PROGRESS)' src/ tests/ scripts/` returns nothing.
- `grep -rnE 'from substrate\.topologies\.session\.vocabulary import.*(FILE_WRITTEN|TOPOLOGY_RUN_STARTED)' ../substrate-ui/` returns nothing.
- `SESSION_KINDS` is still 23 strings, `TURN_END_KINDS` is still 2, `LEGACY_SESSION_KINDS` is still 2 — exact byte-for-byte contents.
- Substrate-side `.venv/bin/python -c "from substrate.topologies.session.vocabulary import SESSION_KINDS, TURN_END_KINDS, LEGACY_SESSION_KINDS; assert len(SESSION_KINDS) == 23; assert TURN_END_KINDS == frozenset({'Returned', 'Park'}); assert LEGACY_SESSION_KINDS == frozenset({'Park', 'FinalAnswer'}); print('kinds ok 23')"` prints `kinds ok 23`.
- Substrate-ui-side `.venv/bin/python -c "import sys; sys.path.insert(0, '../substrate-ui'); from substrate_boundary import FILE_WRITTEN, TOPOLOGY_RUN_STARTED; assert FILE_WRITTEN == 'FileWritten'; assert TOPOLOGY_RUN_STARTED == 'TopologyRunStarted'; print('boundary ok')"` prints `boundary ok`.
- `lint-imports` passes (3 kept, 0 broken).
- Every record on disk byte-identical.

## Prerequisites

- 511 closed (BLACKBOARD 2026-12-04, commit `ed9e5ed7`).
- 512 closed-partial (worker correctly stopped on the cross_repo scope error; nothing landed).

## Context files

Read each IN FULL (no `offset`/`limit`):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `src/substrate/topologies/session/structs.py`, `session/vocabulary.py`, `session/transcript.py`, `tool_loop/kinds.py`, `tool_loop/__init__.py`, `app.py`, `cli.py` lines 1030–1060.
- `tests/test_kind_constants_match_structs_107.py`, `tests/substrate_ui_boundary_names.py`, `tests/test_substrate_ui_boundary_contract.py`.
- `../substrate-ui/substrate_boundary.py` — the full file.
- `../substrate-ui/scripts/gen_kinds.py`.
- Every consumer file the live grep returns.

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- 23 session + 4 tool_loop event-kind string constants gone from `.py` files in both repos.
- `SESSION_KINDS`, `TURN_END_KINDS`, `LEGACY_SESSION_KINDS` keep their exact contents; derivation changed.
- `substrate_boundary.py` locally defines `FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED` from `FileWritten.__name__` and `TopologyRunStarted.__name__`; `gen_kinds.py` reads the same string values.
- `app.MODEL_REPLY`, `app.FINAL_ANSWER`, `app.TOOL_CALL`, `app.TOOL_RESULT` are module-level strings derived from Struct `__name__`; `cli.py:1039-1050` reads them unchanged.
- `transcript.py`'s `_KIND_*` aliases are derived from Struct `__name__`; the 12 call sites unchanged.
- `tests/substrate_ui_boundary_names.py` has 103 tuples (was 104); the path count stays at 31.
- `tests/test_substrate_ui_boundary_contract.py` asserts `len(BOUNDARY_NAMES) == 103`.
- `tests/test_kind_constants_match_structs_107.py` has a body that references no deleted constant and asserts the frozensets enumerate the correct Struct names.
- `lint-imports` passes (3 kept, 0 broken).
- Every record on disk byte-identical.
- Hand-author log in `process/WORKING_AGREEMENT.md` has one new dated line naming this card.

## Artifact contract

### Files modified

Substrate side:
- `src/substrate/topologies/session/vocabulary.py` (constants deleted; frozensets redirected; new imports).
- `src/substrate/topologies/tool_loop/kinds.py` (constants deleted).
- `src/substrate/app.py` (4 kind lines retooled).
- Each consumer file the live grep returns (session leaves, tool_loop leaves, runs, tests, support).
- `tests/substrate_ui_boundary_names.py` (two tuples removed; one added).
- `tests/test_substrate_ui_boundary_contract.py` (count assertion 104→103; docstring text).
- `tests/test_kind_constants_match_structs_107.py` (body repurposed; file name kept).
- `process/WORKING_AGREEMENT.md` (Hand-author log entry).

Substrate-ui side:
- `../substrate-ui/substrate_boundary.py` (import change; two derived string definitions; `TopologyRunStarted` added to boundary `__all__`).

### Command exit codes

Run on this machine. Each must exit 0 before close.

Substrate side (from the substrate worktree):
- The substrate one-liner `kinds ok 23`.
- `.venv/bin/python -m pytest tests/test_kind_constants_match_structs_107.py -q`.
- `.venv/bin/python -m pytest tests/test_substrate_ui_boundary_contract.py -q`.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q`.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15/0/1/1.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 3 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.

Substrate-ui side (from the substrate-ui worktree):
- The substrate-ui one-liner `boundary ok`.
- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Observation contract

Golden master byte-identical: wire kinds equal Struct class names, so `UserMessage.__name__ == "UserMessage" == <deleted constant>`. A session run writes the same records; a replay reads the same records; conformance passes. substrate-ui's `gen_kinds.py` reads the same string values through the boundary.

## Done criteria

Event-kind string constants gone from both repos' `.py` files. Consumers compare `Struct.__name__`. Frozensets preserve exact contents. Boundary module derives the two still-public string names locally. Boundary pin list and count assertion updated. Parity test repurposed. Hand-author log records the atomic exception. All gates green on both repos.

## Notes to the builder

- Run the live grep before editing each consumer file. The card's list is a hint; the grep is the authority.
- A false-positive substring match (e.g. `t._KIND_USER_MESSAGE`, `PromptSource.USER_MESSAGE`) is NOT a consumer — do not touch it.
- `vocabulary.py`'s new `from .structs import <23 names>` MUST sit after the five vocabulary definitions that `structs.py` imports (`Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession`). If you place it earlier, Python raises ImportError on cold load because `structs.py` would see a vocabulary module that hasn't yet defined those five names.
- `app.py`'s re-exports of `MODEL_REPLY`, `FINAL_ANSWER`, `TOOL_CALL`, `TOOL_RESULT` are consumed by `cli.py` through the attribute (`app.MODEL_REPLY`) — keep the names in `app.__all__` so the attribute access remains; only the derivation changes.
- `transcript.py`'s `_KIND_*` aliases: definitions change; 12 call sites DO NOT.
- Do NOT touch `tests/golden/*/events-*.jsonl`. Wire data is unaffected.
- Do NOT delete the parity test file; repurpose its body.
- If lint-imports reports a broken contract, STOP and name the broken edge.
- If the full suite fails, read the first failure in full — no "flaky" — and report it.
- Commit substrate first with `session: wave C-2 — delete event-kind string constants; consumers compare Struct.__name__ (sprint 513; supersedes 512)`. Commit substrate-ui second with `substrate: boundary locally derives the two retained kind strings from FileWritten.__name__/TopologyRunStarted.__name__ (substrate-ui follow-on for sprint 513)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

- [ ] 23 + 4 constants gone; `SESSION_KINDS` is still 23 strings; `TURN_END_KINDS`/`LEGACY_SESSION_KINDS` preserved.
- [ ] `app.MODEL_REPLY`, `app.FINAL_ANSWER`, `app.TOOL_CALL`, `app.TOOL_RESULT` resolve to the correct strings.
- [ ] `transcript.py`'s `_KIND_*` aliases derive from Struct `__name__`; call sites unchanged.
- [ ] `substrate_boundary.py` locally defines `FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED`; they equal `"FileWritten"` and `"TopologyRunStarted"`.
- [ ] `tests/substrate_ui_boundary_names.py` has 103 tuples; path count 31; `TopologyRunStarted` added at the session path.
- [ ] `tests/test_substrate_ui_boundary_contract.py` asserts `== 103`.
- [ ] Parity test body repurposed; file name unchanged.
- [ ] Hand-author log has one new entry.
- [ ] Golden master byte-identical; all gates green on both repos.
- [ ] Two commits (substrate + substrate-ui), no attribution footers, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- Both commit SHAs.
- The four invariant grep outputs (should be empty / 0).
- The two one-liner outputs (`kinds ok 23`, `boundary ok`).
- The pass/fail tally from every command in Command exit codes.
- The exact count of files touched in each repo.
- Any consumer the Scope list omitted that the live grep surfaced, with the reason.

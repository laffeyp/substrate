---
id: 01
status: closed
phase: 0
pass_kind: architecture
---

## scope

Add one session-topology vocabulary tag, `ModelReplyFragment`, so reply text can stream as deltas without touching `ModelReply`. Prepend a `v0.25` status line to `process/signals/session-vocabulary.md` and add a new section § AJ defining `ModelReplyFragment` — additive, mirroring § AI (`ModelThinking`) — carrying `chunk: str`, `offset: int`, `eof: bool`, `turn_index: int`, `step: int`. Add the frozen `ModelReplyFragment` Struct to `src/substrate/session/structs.py` directly beside `ModelThinking`. `ModelReply` (§ K) is not changed: it stays one per model call, terminal, carrying `stop_reason` and `usage`. No runtime code emits the new tag in this sprint; sprint 03 is its first consumer (named below per the primitive-plus-consumer rule). The kernel vocabulary `process/signals/0.7.json` is not touched — it holds only the twelve `substrate.*` lifecycle kinds. Done when: `session-vocabulary.md` carries the v0.25 line and § AJ; `structs.py` defines `class ModelReplyFragment(Struct, frozen=True)` with those five fields; `uv run mypy` and `uv run ruff check .` exit 0; the session test suite still collects and passes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full).
- `../sdd-kit-3/grammar/PRINCIPLES.md` — the vocabulary discipline: commitment 3 (workers propose, ratify on the grounds, bump the version, record) and the eight proposal kinds; this is a `NEW_TAG_PROPOSED`.
- `process/WORKING_AGREEMENT.md` — project overrides: strict validator-extras; the canonical home registry (the session vocabulary lives at `process/signals/session-vocabulary.md`; the Structs at `src/substrate/session/structs.py`); the Sprint-183 primitive-plus-consumer rule.
- `process/signals/session-vocabulary.md` — the session vocabulary, v0.24. Read the top status lines, § K (`ModelReply`, v0.3) and § AI (`ModelThinking`, v0.24). § AJ is the new section; mirror § AI's shape and prose.
- `src/substrate/session/structs.py` — where the session event Structs live. Read `ModelThinking` (its five fields and docstring) and `ModelReply`. Add `ModelReplyFragment` beside `ModelThinking`.
- `process/planning/2026-12-07-streaming-model-output/PLAN-2026-12-07-streaming-model-output-r2.md` — the design; stage SV and the "Streaming thinking is free; streaming reply text is a vocabulary change" section give the reason the new tag is required.
- `process/BLACKBOARD.md` — read the tail for the two 2026-12-07 `agent-resolved` entries recording why `ModelReply` cannot be split.

## signal contract

### Emits

- No runtime signal fires in this sprint — it is a declaration. The tag it declares, `ModelReplyFragment`, is first emitted in sprint 03.

### Consumes

- `process/signals/session-vocabulary.md` (§ K, § AI).
- `src/substrate/session/structs.py` (`ModelThinking`, `ModelReply`).

### Invariants

- `ModelReply`'s Struct and its § K meaning are unchanged: one per call, with `stop_reason` and `usage`.
- `ModelThinking` is unchanged.
- The kernel vocabulary `process/signals/0.7.json` is not modified.
- No existing section of `session-vocabulary.md` is edited; v0.25 is a new top status line plus a new § AJ (additive, per the § H convention the file states).
- `ModelReplyFragment` carries no `stop_reason` and no `usage` — it is non-terminal by construction, so no turn-control trigger can key on it.

## artifact contract

### Files created

- none

### Files modified

- `process/signals/session-vocabulary.md` — prepend the v0.25 status line at the top (above the v0.24 line); add § AJ after § AI.
- `src/substrate/session/structs.py` — add `class ModelReplyFragment(Struct, frozen=True)` beside `ModelThinking`.

### Content assertions

- `process/signals/session-vocabulary.md` contains `v0.25` in a new top status line naming § AJ and `ModelReplyFragment`.
- `process/signals/session-vocabulary.md` contains a `## AJ` (or `§ AJ`) section defining `ModelReplyFragment` with fields `chunk`, `offset`, `eof`, `turn_index`, `step`, and states it is additive and that `ModelReply` is unchanged.
- `src/substrate/session/structs.py` contains `class ModelReplyFragment(Struct, frozen=True)` with fields `chunk: str`, `offset: int`, `eof: bool`, `turn_index: int`, `step: int`.
- `src/substrate/session/structs.py` still contains `class ModelReply` and `class ModelThinking` unchanged.

### Command exit codes

- `uv run ruff check .` returns 0
- `uv run ruff format --check .` returns 0
- `uv run mypy` returns 0
- `uv run pytest tests/session -q` returns 0

## observation contract

Not a behavior-touching sprint — `pass_kind: architecture`, a declaration with no emit path. The observation of the behavior it enables is sprint 03's. The one check beyond the content assertions: if a session-vocabulary parity or lifecycle-count test exists (grep `tests/` for a test that counts session Structs or asserts vocabulary parity), run it and confirm it still passes with the added Struct; if adding `ModelReplyFragment` breaks such a count, the test's expected number is updated in the same sprint and the change noted.

## done criteria

The session vocabulary declares `ModelReplyFragment` at v0.25 (§ AJ, additive) and the frozen Struct exists beside `ModelThinking`, with `ModelReply` and the kernel vocabulary untouched and the type and lint gates green.

## notes

- Primitive-plus-consumer (WORKING_AGREEMENT, Sprint 183): this sprint adds a new event kind with no in-sprint consumer. Its named next-sprint consumer is **sprint 03** (S1, Ollama native-tools streaming), which emits `ModelReplyFragment`. Sprint 03 exists on disk as `pending` before this card closes.
- Mirror § AI exactly in shape: `ModelThinking` carries `chunk`, `offset`, `eof`, `turn_index`, `step` and splits one blob into many frames with `offset` the running sum and exactly one `eof: true` last. `ModelReplyFragment` is the same shape for reply text.
- Do not register the kind in any topology's `producer_kind(schemas=[...])` here unless `structs.py` or a parity test requires the Struct to be importable from a specific place; registration beside the emit site is sprint 03's work. If a parity test requires the kind be registered to pass, make the minimal registration and note it.
- Ratification is agent-resolved, as every session-vocabulary version since v0.3 has been; append the `agent-resolved` entry to `process/BLACKBOARD.md` and state it in chat, per AGENTS.md resolve-and-record.

## self-review checklist

- [ ] Scope names one verifiable property: § AJ + the Struct, `ModelReply` unchanged.
- [ ] `context_files` covers the vocabulary file, the structs file, the grammar discipline, and the design.
- [ ] Signal contract's Emits is honest (none at runtime; the tag is first emitted in 03).
- [ ] Artifact contract is gradable (grep-able content assertions; runnable gates).
- [ ] Not behavior-touching; observation contract limited to the parity-test check.
- [ ] ≤2 files, one concept (the vocabulary file + the structs file).

---
id: 02
status: closed
phase: 0
pass_kind: functional
---

## scope

Write a characterization test that pins the turn invariant the streaming change puts at risk: a session turn ends exactly once. Drive a real session topology with a fake responder that returns, in one call, thinking text, reply text, and a tool call, then a second call that ends the turn — and assert the record holds exactly one `Returned` for that turn and exactly one language pass, with the model events arriving incrementally in time, not on one shared timestamp. The test passes against today's buffered code (one `ModelReply` per call, one `Returned`) and must keep passing after sprints 03 and 05 make the model step stream frames. It is the guard that catches a streaming implementation that returns the turn on the first reply delta. Done when: the new `tests/session/` spec exists, drives the real `session_topology` (not a hand-built stub), asserts one `Returned` and one language pass per turn, and `uv run pytest <the new spec>` exits 0 on the current tree.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full). The Rubber Duck Pass's "order violation" category is the class this guard mechanizes.
- `process/WORKING_AGREEMENT.md` — project overrides: the observation surface is the run record on disk; behavior is graded by sequenced events in the record (not a UI). Build commands.
- `src/substrate/session/topology.py` — the session topology. Read the model step (`_model`, lines ~560–660), the trigger set (~1471–1779), `_turn_open` (1280) and `_final_reply` (1285), `RETURN_ON_REPLY` (1654) and `LANGUAGE_ON_REPLY` (1627). The invariant: `_turn_open` is `_RETURNED_TURNS < _USER_TURNS` — one `Returned` per turn.
- `src/substrate/session/structs.py` — `UserMessage`, `ModelReply`, `ModelThinking`, `ToolCall`, `ToolResult`; the `Returned` event and its producer.
- `tests/session/` — read two or three existing session topology tests to follow the project's fixture style: how they build a `SessionConfig`, supply a fake/deterministic responder, run the topology to a record, and read events back (`assert_event`/`assert_sequence` from `substrate/testing.py`, or the record read model). Reuse the existing deterministic responder or fake-driver helper rather than inventing one.
- `src/substrate/testing.py` — `assert_event`, `assert_no_event`, `assert_sequence`.
- `process/planning/2026-12-07-streaming-model-output/PLAN-2026-12-07-streaming-model-output-r2.md` — the design; the "immutable substrate" layer and the S0 stage describe what this guard protects.
- `process/planning/2026-12-07-streaming-model-output/ROADMAP-2026-12-07-streaming-model-output-r1.md` — "the guard is the spine".

## signal contract

### Emits

- The test drives the session topology, which emits the session vocabulary's own tags: `UserMessage`, `PromptComposed`, `ModelThinking`, `ModelReply`, `ToolCall`, `ToolResult`, and the turn-end `Returned` (plus the `substrate.*` lifecycle kinds). The test asserts over these; it declares no new tag.

### Consumes

- `src/substrate/session/topology.py`, `src/substrate/session/structs.py`, `tests/session/` fixtures, `src/substrate/testing.py`.

### Invariants

- The test drives the real `session_topology`, not a reconstructed subset of it (so it exercises the real triggers).
- The test reads behavior from the record (sequenced events), per the project's record-as-observation-surface override.
- The test adds no production code and changes no production file.

## artifact contract

### Files created

- `tests/session/test_turn_returns_once_under_streaming_<slug>.py` (pick a clear slug; place it where the session tests live).

### Files modified

- none in `src/`. If the chosen fake responder does not yet support returning thinking + reply + tool call in one call, extend the existing test helper in `tests/` (not in `src/`), or script it inside the test file.

### Content assertions

- The new spec imports and runs the real `session_topology` / `SessionConfig` path (grep shows it constructs the topology the daemon uses, not an ad-hoc `TopologyBuilder`).
- The spec asserts exactly one `Returned` event for a single-turn run (e.g. `assert len([e for e in events if kind==Returned]) == 1`).
- The spec asserts exactly one language pass for that turn (one language producer run / one `LanguageProfile`-class event, per how the topology records the language pass).
- The spec asserts the turn's `ModelThinking`/`ModelReply` events are present and that the test can distinguish an incremental sequence from a single burst (an assertion keyed on event count or ordering that a per-delta implementation satisfies and a one-return-per-delta bug violates).

### Command exit codes

- `uv run pytest tests/session/test_turn_returns_once_under_streaming_<slug>.py -q` returns 0
- `uv run ruff check .` returns 0
- `uv run mypy` returns 0

## observation contract

### Driving steps

- Build a `SessionConfig` for the real `session_topology` with a fake/deterministic responder scripted to: call 1 → thinking text + reply-with-tool-call (`stop_reason=tool_use`); tool runs; call 2 → reply that ends the turn (`stop_reason=end_turn`). One `UserMessage` opens the turn.

### Expected record events

- Exactly one `Returned` for the turn.
- Exactly one language pass for the turn.
- `UserMessage` precedes the model events; the terminal `ModelReply` (stop_reason not `tool_use`) is what `_final_reply` matches.

### Expected runtime signals

- `UserMessage`, `PromptComposed`, `ModelReply` (×2: one `tool_use`, one terminal), `ToolCall`, `ToolResult`, `Returned` (×1). `ModelThinking` present if the fake emits thinking.

## done criteria

A session test drives the real topology through a thinking-plus-reply-plus-tool turn and asserts one `Returned` and one language pass, green on today's tree, ready to catch any streaming card that ends the turn early.

## notes

- This guard is written before the streaming cards precisely so it pins today's correct behavior first (the safety-net / characterization pattern). On the current tree the model step emits one `ModelReply` per call and one `Returned` per turn, so the test passes now; sprints 03/05 must keep it green.
- The incremental-arrival assertion cannot fully exercise per-delta frames until sprint 03 emits them. Write the assertion so it holds today (one terminal `ModelReply`, one `Returned`) and tightens naturally once fragments arrive — e.g. assert `Returned` count is 1 regardless of how many `ModelReplyFragment`/`ModelThinking` frames precede it. Do not hard-code an expected fragment count that only sprint 03 can produce.
- Use the project's existing deterministic responder if one exists (grep `tests/` and `src/substrate/models/models.py` for `DeterministicResponder`); do not add a new responder to `src/`.

## self-review checklist

- [ ] Scope names one verifiable property: one `Returned` + one language pass per streamed turn.
- [ ] `context_files` covers the topology, the triggers, the test fixtures, the testing helpers.
- [ ] Emits references only real session-vocabulary tags.
- [ ] Artifact contract is gradable (the spec runs; the count assertions are concrete).
- [ ] Observation contract present (functional sprint): driving steps + expected record events.
- [ ] ≤2 files, one concept (one new test spec; at most one test-helper extension, never in `src/`).

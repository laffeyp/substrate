---
id: 05
status: pending
phase: 1
pass_kind: functional
---

## scope

Surface a harness delegate's reasoning and interim reply text, which the record drops today. A harness CLI (Claude Code, Codex, cursor-agent) streams JSON lines; `_harness_stream` (`src/substrate/session/topology.py:713–853`) already yields the delegate's tool calls live, but `ClaudeStreamParser` (`src/substrate/models/harness_streams.py:125–176`) reads only `tool_use`, `tool_result` and the final `result` — it never reads the `thinking` or `text` content parts of `assistant` messages, so a delegate's reasoning is never recorded and its reply text lands only at process exit. Teach `ClaudeStreamParser` (and, where the stream carries them, `CodexJsonParser` and `CursorStreamParser`) to emit a thinking item and an interim-text item from `assistant` content parts, carry them through `_harness_stream` and the model step as live `ModelThinking` and `ModelReplyFragment` frames, and leave the terminal `ModelReply` (built from the final `result`) unchanged. Done when: a claude harness turn records its thinking and interim reply as `ModelThinking`/`ModelReplyFragment` frames as the lines arrive, the terminal `ModelReply` still carries the final reply text and usage, sprint 02's guard stays green, and the full gate exits 0.

## prerequisites

- sprint 01 (the `ModelReplyFragment` tag and Struct)
- sprint 02 (the turn-invariant guard)

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full).
- `../sdd-kit-3/TECHNIQUES.md` — technique #245 (streaming token boundaries as signals), #46 / the LLM-integration "external SDK reverse-engineer-first" rule — the stream formats are a bridge; honor the real line shapes.
- `process/WORKING_AGREEMENT.md` — bridge-mapping discipline, canonical home registry (`harness_streams.py` and `topology.py` in `src/substrate/`), build commands, Sprint-183 primitive-plus-consumer (this sprint is a second consumer of sprint 01's tag).
- `src/substrate/models/harness_streams.py` — read the whole file. `ClaudeStreamParser._event` (134–176) iterates `assistant`/`user` message content parts (line 142) but branches only on `tool_use`/`tool_result`; a `thinking`-type part and a `text`-type part are dropped. The stream-format evidence paths are named in the module docstring (`substrate-ui/process/planning/evidence-2026-10-10-harness-streams/`). `StreamReply` (52) is yielded last. Add new `StreamItem` kinds for a thinking delta and a text delta.
- `src/substrate/session/topology.py` — `_harness_stream` (713–853): the merged-queue loop (785–823) that maps `StreamToolCall`/`StreamToolResult`/`StreamUsage`/`StreamReply` to record events; `box["text"]` set only from `StreamReply` today. The harness branch of `_model` (605–624) consumes `_harness_stream`. `thinking_text` is `""` for harness drivers (582, set only on native/respond at 603/633). Read `_final_reply` (1285), `_turn_open` (1280).
- `src/substrate/session/structs.py` — `ModelThinking`, `ModelReplyFragment`, `ModelReply`.
- `process/signals/session-vocabulary.md` — § AI, § AJ, § K; § Q (the harness stream vocabulary) if present.
- `process/planning/2026-12-07-streaming-model-output/PLAN-2026-12-07-streaming-model-output-r2.md` — stage S3 and audit instances B1/B2.
- `tests/` — the harness-stream parser tests (feed scripted JSON lines, assert parsed items) and the session tests; sprint 02's guard spec. Extend the parser tests with thinking/text lines.

## signal contract

### Emits

- `ModelThinking` (chunk, offset, eof, turn_index, step) — new for the harness path: emitted as `assistant` `thinking` parts arrive, where today harness thinking is never recorded.
- `ModelReplyFragment` (chunk, offset, eof, turn_index, step) — new for the harness path: emitted as `assistant` `text` parts arrive.
- `ModelReply` (text, stop_reason, usage, turn_index, step) — unchanged: built from the final `result`, one per call, terminal.
- `HarnessToolCall`, `HarnessToolResult`, `ToolCall` (MCP) — unchanged; still stream live.

### Consumes

- `src/substrate/models/harness_streams.py` (the parsers), `src/substrate/session/topology.py` (`_harness_stream`, the harness branch of `_model`).

### Invariants

- The terminal `ModelReply` is unchanged: one per call, from the `result` event, with `stop_reason` and `usage`; fragments carry neither.
- The turn returns exactly once (sprint 02's guard stays green).
- Where a harness stream does not carry interim text or thinking (Codex/cursor may not), nothing is invented — those parsers emit the new items only if the stream has them; absence records as today (truth over fake-emit, technique #47).
- MCP tool-call echo-suppression and the `HarnessToolCall`/`HarnessToolResult` mapping are unchanged.
- `ModelReply.text` from the `result` event is the reply of record; the interim `ModelReplyFragment`s are presentation-grade deltas the window reconciles against it.

## artifact contract

### Files created

- none (parser/session tests may be added under `tests/`).

### Files modified

- `src/substrate/models/harness_streams.py` — new `StreamItem` kinds (e.g. `StreamThinking`, `StreamText`) and `ClaudeStreamParser` emitting them from `assistant` content parts of type `thinking` and `text`; Codex/cursor parsers emit them only where their stream carries interim thinking/text.
- `src/substrate/session/topology.py` — `_harness_stream` maps the new items to `ModelThinking` / `ModelReplyFragment` and yields them live; the harness branch of `_model` passes them through.

### Content assertions

- `harness_streams.py` defines the new stream-item type(s) and `ClaudeStreamParser._event` reads `part.get("type") == "thinking"` and `== "text"` (not only `tool_use`/`tool_result`).
- `_harness_stream` yields `ModelThinking` and `ModelReplyFragment` for those items (grep shows the mapping in the merged-queue loop).
- The terminal `ModelReply` is still built from `StreamReply`/the `result` event with its `stop_reason` and `usage`.
- A parser unit test feeds an `assistant` message carrying a `thinking` part and a `text` part and asserts the new items are produced in order with correct `chunk`/`offset`.

### Command exit codes

- `uv run pytest tests/ -q -k "harness or stream"` returns 0 (the parser tests)
- `uv run pytest tests/session -q` returns 0
- `uv run pytest <sprint 02's guard spec>` returns 0
- `uv run mypy` returns 0
- `uv run ruff check .` returns 0
- `uv run ruff format --check .` returns 0

## observation contract

### Driving steps

- A parser test: feed a scripted Claude stream-json sequence — an `assistant` message with a `thinking` content part, then one with a `text` content part, then a `tool_use`, then a `result` — and assert the parser emits thinking, text, tool-call, and the final reply+usage in that order.
- A session test: drive the harness branch of `_model` with a fake `astream` yielding those lines over time; assert the record carries `ModelThinking` and `ModelReplyFragment` frames before the terminal `ModelReply`, and one `Returned`.

### Expected record events

- `ModelThinking` and `ModelReplyFragment` frames with distinct offsets and non-identical timestamps within the turn, then one terminal `ModelReply` (from `result`), then one `Returned`.
- `HarnessToolCall`/`HarnessToolResult` still present and still live.

### Expected runtime signals

- As above; a Codex/cursor fake whose stream carries no interim thinking records no `ModelThinking` for that turn (absence is correct, not a failure).

## done criteria

A claude harness turn records its reasoning and interim reply as time-separated frames while its tool calls still stream, the terminal `ModelReply` is unchanged, and one `Returned` holds, with the full gate green.

## notes

- **Zero comments, zero docstrings.** Write no `#` comment lines and no docstrings (module, class, or function) in any file you touch. The code documents itself; if a piece needs a comment to be understood, rewrite the piece. The only `#` lines allowed are the two-line SPDX license header a new file requires and `# type:`/`# noqa:` pragmas a line genuinely needs. Assert failure messages stay. If an existing function you edit already has a docstring, leave that peer's docstring; do not add new ones.
- Claude Code `--output-format stream-json --verbose` carries thinking as `assistant` message content parts of type `thinking` and reply text as parts of type `text`; the parser's content-part loop already visits every part (line 142) — this sprint adds two branches to it. Confirm the exact shape against the evidence paths the module docstring names before authoring (bridge-mapping-first).
- Codex (`exec --json`) and cursor (`--output-format stream-json`) are coarser; only emit the new items where their stream genuinely carries interim thinking/text. Do not synthesize deltas from the final message.
- File-disjoint from sprint 03 except for `topology.py` (03 touches the native branch 585–603; this touches the harness branch 605–624 and `_harness_stream` 713–853). If 03 and 05 run in parallel worktrees (CT-3), the `topology.py` merge is at those distinct regions; otherwise run 05 after 03.
- This sprint is a second consumer of sprint 01's `ModelReplyFragment`.
- Rubber Duck Pass at close: missing-pair (fragment streams end in `eof`), order-violation (one `Returned`), payload-anomaly (no usage on fragments), vocabulary-gap (no new tag invented for Codex/cursor — absence recorded honestly).

## self-review checklist

- [ ] Scope names one verifiable property: harness thinking + interim reply recorded as frames, terminal `ModelReply` unchanged, one `Returned`.
- [ ] `context_files` covers the parsers, `_harness_stream`, the harness branch, the vocabulary, the tests.
- [ ] Emits references only real session-vocabulary tags (incl. sprint 01's `ModelReplyFragment`).
- [ ] Artifact contract is gradable; the parser unit test is named.
- [ ] Observation contract present (functional, behavior-touching).
- [ ] ≤2 source files, one concept (the parsers + the harness stream mapping). Test files do not count.

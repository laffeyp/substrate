---
id: 03
status: pending
phase: 1
pass_kind: functional
---

## scope

Make the Ollama native-tools turn stream. Today the native branch of the session model step does one blocking `achat_tools_metered` call (`src/substrate/session/topology.py:585–603`) through `OllamaResponder._achat` with `stream: False`, then yields `ModelThinking`, `ModelReply` and `ToolCall` in a burst (lines 638–649); the whole generation is silent until it ends. Add a streaming assembler on `OllamaResponder` beside `streamed_reply` (`src/substrate/models/models.py`) that consumes `astream_chat` (already present at `models.py:524`, `stream: true`) with `tools` set, accumulating `message.content` and `message.thinking` deltas and reading `tool_calls` off the final chunk, returning the accumulated content, accumulated thinking, tool calls and provider usage. Rewire the native branch of `_model` in `topology.py` to drive it: yield a `ModelThinking` frame per thinking delta and a `ModelReplyFragment` frame (sprint 01's tag) per reply-text delta as they arrive, then the terminal `ModelReply` once (full reply text, `stop_reason`, `usage`) and the `ToolCall` if one was chosen. `ModelReply` stays one-per-call and terminal; the turn still returns exactly once (sprint 02's guard). Done when: a `glm-5.3:cloud` (or any thinking Ollama) native-tools turn records its thinking and reply as time-separated `ModelThinking`/`ModelReplyFragment` frames before the terminal `ModelReply`; sprint 02's guard stays green; the full gate (`scripts/ci_local.sh` or the single-version gate) exits 0.

## prerequisites

- sprint 01 (the `ModelReplyFragment` tag and Struct)
- sprint 02 (the turn-invariant guard)

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full).
- `../sdd-kit-3/TECHNIQUES.md` — technique #245 "Streaming token boundaries as signals" (emit per-chunk signals with cumulative state) is the discipline here; #43 (refactor as behavior-preserving chain) and #51 (summary + paired detail) are relevant.
- `process/WORKING_AGREEMENT.md` — the Ollama bridge mapping (`/api/chat`, `/api/show`), strict validator-extras, the canonical home registry (`OllamaResponder` in `src/substrate/models/models.py`; the session model step in `src/substrate/session/topology.py`), build commands, the Sprint-183 primitive-plus-consumer rule (this sprint is sprint 01's consumer).
- `src/substrate/models/models.py` — read `OllamaResponder` (278–646) in full: `_request` (note `stream` is hard-set, line ~385), `_achat` (486), `achat_tools`/`achat_tools_metered` (610/622), `respond` (598), `astream_chat` (524, the NDJSON streaming call — the final line carries `done: true`, token counts, and native `message.tool_calls`), and `streamed_reply` (580, which assembles content-only today). The new assembler sits beside `streamed_reply` and must also accumulate `thinking` and surface `tool_calls`.
- `src/substrate/session/topology.py` — read the model step `_model` (≈560–660): the native branch (585–603), `thinking_frames` use (638), the `ModelReply`/`ToolCall` yields (640–658), `parse_tool_call`, `_usage_of`. Read `_final_reply` (1285), `_turn_open` (1280), the answer stop_reasons (575, 652), and the tool_use-forces-ToolCall invariant (642–645) to see why only `ModelReply` may carry a terminal `stop_reason`.
- `src/substrate/session/structs.py` — `ModelThinking` (§ AI shape: chunk/offset/eof/turn_index/step), `ModelReplyFragment` (sprint 01, same shape), `ModelReply` (terminal, stop_reason + usage), `ToolCall`.
- `process/signals/session-vocabulary.md` — § AI (`ModelThinking`), § AJ (`ModelReplyFragment`, v0.25), § K (`ModelReply`).
- `process/planning/2026-12-07-streaming-model-output/PLAN-2026-12-07-streaming-model-output-r2.md` — stages SV and S1; the "ModelReply drives the turn" section.
- `tests/session/` and `tests/` for `models.py` — the existing Ollama-responder tests and session tests to extend and to keep green; the streaming assembler needs a unit test with a fake NDJSON stream.

## signal contract

### Emits

- `ModelThinking` (chunk, offset, eof, turn_index, step) — now one frame per thinking delta as it arrives, where today it is one blob per turn.
- `ModelReplyFragment` (chunk, offset, eof, turn_index, step) — new: one frame per reply-text delta as it arrives.
- `ModelReply` (text, stop_reason, usage, turn_index, step) — unchanged: one per call, terminal, carrying the full reply text and the provider usage.
- `ToolCall` (call_id, tool, args, step) — unchanged, when the model chose a tool.

### Consumes

- `src/substrate/models/models.py` (`OllamaResponder`, `astream_chat`, `streamed_reply`), `src/substrate/session/topology.py` (`_model` native branch).

### Invariants

- `ModelReply` stays one per call, terminal, with `stop_reason` and `usage`. No `ModelReplyFragment` carries a `stop_reason` or `usage`.
- The turn returns exactly once: sprint 02's guard stays green.
- `usage` on the terminal `ModelReply` is the provider's real accounting from the stream's final chunk (`eval_count`/`prompt_eval_count`/durations), not estimated — the same values `_usage` reads today.
- The native-tools path's chosen `ToolCall` and the terminal `ModelReply.text` are byte-equivalent to what the blocking path produced for the same model output (behavior-preserving except for the added intermediate frames).
- The kernel append cycle and the record format are untouched.

## artifact contract

### Files created

- none (a new test may be added under `tests/`).

### Files modified

- `src/substrate/models/models.py` — a streaming assembler method on `OllamaResponder` beside `streamed_reply`, consuming `astream_chat(prompt, tools, system)`, accumulating content + thinking, reading the final chunk's `tool_calls` and usage.
- `src/substrate/session/topology.py` — the native branch of `_model` (585–603 and the 638–658 emit region) rewired to consume the assembler and yield `ModelThinking` + `ModelReplyFragment` incrementally, then the terminal `ModelReply` (+ `ToolCall`).

### Content assertions

- `models.py` contains a new method (e.g. `astream_tools` / `streamed_tool_reply`) that calls `astream_chat` and yields or returns thinking deltas, content deltas, tool calls, and usage.
- `topology.py`'s native branch no longer calls `achat_tools_metered`/`achat_tools` as a single blocking await for a streaming-capable responder; it consumes the assembler and yields `ModelReplyFragment`.
- `topology.py` still yields exactly one terminal `ModelReply` per call with `stop_reason` in {`end_turn`, `wrap_up`, `tool_use`} and `usage`.
- A unit test drives the assembler with a scripted NDJSON stream (content + thinking deltas + a final `done` chunk with `tool_calls` and counts) and asserts the accumulated reply, thinking, tool call and usage.

### Command exit codes

- `uv run pytest tests/session -q` returns 0
- `uv run pytest tests/ -q -k "ollama or model or stream"` returns 0 (the responder tests)
- `uv run pytest <sprint 02's guard spec>` returns 0
- `uv run mypy` returns 0
- `uv run ruff check .` returns 0
- `uv run ruff format --check .` returns 0

## observation contract

### Driving steps

- A session test with a fake responder that exposes `astream_chat` yielding, over several chunks, thinking deltas then content deltas then a final chunk with a `tool_calls` entry and token counts; run one native-tools turn of the real `session_topology`.
- If a live `glm-5.3:cloud` run is used for manual confirmation, that is a convenience, not the graded path; the graded path is the fake-stream session test (no network in CI).

### Expected record events

- Within the turn, two or more `ModelThinking` frames and/or two or more `ModelReplyFragment` frames carrying distinct `offset`s and timestamps that are not all equal (the record proves incremental arrival).
- Exactly one terminal `ModelReply` after the fragments, carrying the full reply text and provider usage.
- Exactly one `Returned` for the turn (sprint 02's guard).

### Expected runtime signals

- `ModelThinking`, `ModelReplyFragment`, `ModelReply`, `ToolCall` as above; `offset` on the last frame of each stream is the running sum and exactly one carries `eof: true`.

## done criteria

The Ollama native-tools turn streams its reasoning and reply into the record as time-separated frames and still ends with one terminal `ModelReply` and one `Returned`, with the full gate green.

## notes

- `astream_chat` already exists and yields raw NDJSON chunk dicts; the assembler's job is to fold them (content, thinking) and pull `tool_calls`/usage from the `done` chunk, reusing `_content`/`_usage`/`streamed_reply`'s reading logic so a `done_reason == "length"` still raises the same error.
- Non-streaming callers of `achat_tools`/`achat_tools_metered`/`respond` elsewhere (the tool_loop topology, SWE-bench producers) are out of scope; leave them on the blocking path. Only the session model step's native branch changes here.
- Keep the thinking path identical in shape to today except that frames are emitted as deltas arrive rather than split from one blob at the end — `thinking_frames` already splits; the change is the timing/source, not the frame shape.
- This sprint is sprint 01's named consumer (primitive-plus-consumer rule). If sprint 01's Struct shape needs a field it lacks, that is a signal to revisit sprint 01, not to invent a field here.
- Sprint 01's § AJ.4 requires it: `ModelReplyFragment` MUST stay out of `TURN_EVENT_KINDS` (the same exclusion `ModelThinking` has in § AI.3), so a reply's own streamed deltas never re-enter the next prompt's history. Find `TURN_EVENT_KINDS` (grep `src/substrate/session/`; it sits near where `ModelThinking` is excluded) and confirm `ModelReplyFragment` is not in it — this is the one place the new tag must be named-by-absence. Add a test asserting `ModelReplyFragment not in TURN_EVENT_KINDS`.
- Run the Rubber Duck Pass at close: walk the streamed trace, check the missing-pair (every fragment stream ends in `eof`), order-violation (one `Returned`), payload-anomaly (no `usage` on fragments) categories.

## self-review checklist

- [ ] Scope names one verifiable property: native-tools turn streams frames, one terminal `ModelReply`, one `Returned`.
- [ ] `context_files` covers `models.py`, `topology.py`, the vocabulary, the triggers, the tests.
- [ ] Emits references only real session-vocabulary tags (incl. sprint 01's `ModelReplyFragment`).
- [ ] Artifact contract is gradable; the unit test for the assembler is named.
- [ ] Observation contract present (functional, behavior-touching): record frames with spread timestamps + one `Returned`.
- [ ] ≤2 source files, one concept (the assembler + the native branch). The test file does not count against the limit.

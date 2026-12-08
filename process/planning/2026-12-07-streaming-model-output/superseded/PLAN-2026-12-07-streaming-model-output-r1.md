# Streaming model output onto the bus — plan r1

*2026-12-07. Scope: `substrate/`, the session topology's model step and the two model-call transports under `src/substrate/models/`. Baseline: substrate subproject `b3296a3c` (the commit the running `/Applications/Substrate.app` was built from, read from a live session's `RunStarted`). Method: `../../../sdd-kit-3/AGENTS.md`. This is a plan and an audit, not a sprint; no code changes with it.*

## The finding

A live session driven by `glm-5.3:cloud` froze for minutes at a time after each tool result. The window showed nothing, then the whole turn — reasoning, reply, next tool call — appeared at once. Measured on session `s_b1432e9ac0a94800936f80e4` (record `~/.substrate/sessions/s_b1432e9ac0a94800936f80e4/record/events-000001.open.jsonl`), 13 turns:

- The silent gap after `PromptComposed` equals that turn's `ModelReply.usage.wall_ms` to within 3 seconds on every turn (40.73s/40548ms, 103.8s/103764ms, 194.49s/194275ms, …). The time is spent inside the single model HTTP call, not in the kernel's event plumbing and not in the window.
- `ModelThinking`, `ModelReply` and `ToolCall` carry the same timestamp on each turn (seq 347–351 all at +193.75s). The step emits them in one burst when the call returns.
- Throughput is flat at ~230 tokens/second on fast and slow turns alike. The slow turns are slow because GLM-5.3 generates 9,000 to 45,000 completion tokens, almost all of it reasoning. 44,454 tokens at 229/s is 194 seconds of genuine generation.

The model is not hung. It is thinking, and the step shows none of that thinking until it finishes. The gap predates the modular refactor: sessions from before it hold the same shape (`s_075c5de6…` on 2026-11-28, 702s median; `s_19a0f483…` on 2026-11-30, 1,485s max). This is a feature that was never built, not a regression the refactor introduced.

## The class of error

A transport that *can* stream token-by-token, consumed by a blocking call so that nothing reaches the bus until the model call completes; or output the transport carries that the parser never reads. Both produce one symptom: a frozen pane for the whole generation. The kernel's append cycle already writes each event the model step yields the instant it is yielded — the fast-turn timestamps show per-event flushing — so the buffering is entirely in how each driver path produces those yields.

The code already says so. `src/substrate/models/models.py:288`: "`astream_chat` reads the deltas as they arrive. Putting them on the record is not built."

## The audit — four instances, two shapes

### Shape A — streaming transport consumed by a blocking call (burst emit)

**A1. Ollama native-tools turn — the stall the operator watched.**
`src/substrate/session/topology.py:585–603`. The native branch does one `await driver.achat_tools_metered(...)` (or `achat_tools`), which routes through `OllamaResponder._achat` with `stream: False` (`models.py:385`). The whole response — `thinking`, `content`, `tool_calls` — returns after `wall_ms`. Only then do `topology.py:638–649` yield the `ModelThinking` frames, the `ModelReply` and the `ToolCall`. `OllamaResponder.astream_chat` (`models.py:524`) is the streaming sibling and has no caller outside `models.py`. This is the one `glm-5.3:cloud` hit.

**A2. Ollama plain-respond turn.**
`src/substrate/session/topology.py:629`. The non-native, non-harness branch does one `await driver.respond(...)` → `_achat`, `stream: False` (`models.py:603`). Thinking and reply return whole, then yield. This is the path for text-tool-mode Ollama models and for vision calls. Same shape as A1.

### Shape B — output the transport carries that the step never emits (dropped channel)

**B1. A harness delegate's reasoning is never recorded.**
`src/substrate/models/harness_streams.py:134–176`, `ClaudeStreamParser._event`. It iterates each `assistant` message's content parts (line 142) but branches only on `tool_use` and `tool_result`; a `thinking`-type part is dropped. Claude Code's `--output-format stream-json` carries thinking in those parts. So `thinking_text` stays `""` for every harness driver (`topology.py:582`, set only on the native and respond branches at `:603`/`:633`), and `thinking_frames` yields nothing. `CodexJsonParser` and `CursorStreamParser` emit no thinking either. A delegate's whole reasoning is thrown away — not merely unstreamed, uncaptured.

**B2. A harness delegate's reply text lands only at process exit.**
`harness_streams.py:52–57` and `models.py:918`: `StreamReply` is yielded last, once the CLI exits; `topology.py:822` sets the reply only from it. The parser never surfaces the interim `text` parts of `assistant` messages. A harness turn's tool calls do stream live (`_harness_stream`, `topology.py:756–823`, via the merged queue), so between tool calls the pane moves — but a turn that ends in a long written answer with no further tool call shows nothing until the delegate exits.

Shape A is the severe one: the native Ollama path streams nothing for the whole turn. Shape B is narrower — harness tool calls already stream — but it drops the two channels (reasoning, interim text) that would fill the gaps.

## The fix, in order

Each stage is one sprint of at most two files (hard rule 6). The vocabulary does not change: `ModelThinking` already carries multiple frames per turn (the stalled record holds three in one turn), and `ModelReply` already exists. No tag is added; the change is that the frames are emitted as they arrive instead of in a burst.

**Stage 0 — the guard.** A characterization test that asserts events reach the bus incrementally: a fake streaming responder that emits thinking deltas over time, and an assertion that `ModelThinking` events carry spread-out timestamps, not one shared stamp. Follows the safety-net pattern of `2026-11-23-refactor-safety-net/`. Files: a new `tests/session/` spec; no source change. This stage lands first so Stages 1–3 have a failing-then-passing target.

**Stage 1 — Ollama native tools (closes A1).** Add an assembler beside `streamed_reply` (`models.py`) that consumes `astream_chat` with `tools` set and returns the accumulated content, the accumulated thinking, the `tool_calls` off the final chunk, and the provider usage. Rewire the native branch of `topology.py` (585–603) to drive it, yielding a `ModelThinking` frame per thinking delta as it arrives, then `ModelReply` + `ToolCall` from the assembled final. Files: `models.py`, `session/topology.py`.

**Stage 2 — Ollama respond and vision (closes A2).** Point the respond branch (`topology.py:629`) at the same streaming assembler, system text and images carried through. Files: `session/topology.py` (and `models.py` only if the assembler needs an image argument).

**Stage 3 — harness reasoning and interim text (closes B1, B2).** Teach `ClaudeStreamParser` (and, where the stream carries it, `CodexJsonParser`/`CursorStreamParser`) to emit a thinking item and an interim-text item from `assistant` content parts. Carry them through `_harness_stream` and the model step as live `ModelThinking` frames and reply text. Files: `models/harness_streams.py`, `session/topology.py`. One open design point for this stage: whether interim harness reply text needs a distinct "partial reply" semantic or rides the existing `ModelReply`; resolve on the grounds when the stage is carded, or raise it as a vocabulary proposal if a new tag is warranted.

## What does not change

- The kernel append cycle: it already flushes per yielded event.
- The signal vocabulary: `ModelThinking` already supports many frames per turn.
- `substrate-ui`: the window renders what the record carries; once the record carries streamed frames, the pane fills without a UI change. No fix belongs there.

## References

- Evidence: `~/.substrate/sessions/s_b1432e9ac0a94800936f80e4/record/events-000001.open.jsonl`; the comparison across sessions is in `process/BLACKBOARD.md`, 2026-12-07.
- Code: `src/substrate/session/topology.py` (model step 585–658, `_harness_stream` 713–853), `src/substrate/models/models.py` (`OllamaResponder` 278–646, `astream_chat` 524, `streamed_reply` 580, `CliResponder.astream` 846), `src/substrate/models/harness_streams.py` (parsers 105–298).

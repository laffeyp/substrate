# Streaming all model output, with a display-rate dial — plan r2

*2026-12-07. Supersedes r1 (`superseded/PLAN-2026-12-07-streaming-model-output-r1.md`), which scoped only the substrate side of streaming thinking. r2 covers the whole pipeline — reasoning and reply text, every provider — and adds the presentation-layer display-rate control. Scope spans two repos: `substrate/` (the kernel's model step and model transports) and `substrate-ui/` (the window's event intake, reveal metering, and settings). Method: `../sdd-kit-3/AGENTS.md`. A plan and an architecture map, not a sprint; no code changes with it.*

## The goal

Every piece of model output — the reasoning and the reply text — reaches the viewer as it is generated, not in a burst at turn end. The viewer sets how fast it appears: a dial in the settings panel, instant at one end and a slow word-at-a-time reveal at the other, with a separate rate for thinking. The dial cannot outrun the provider; it can only pace or hold what has arrived. This holds for every integration — Ollama, Claude Code, Codex, cursor — not only the Ollama one.

Two constraints from the Architect, both honored by the design below:

1. **The record does not change in meaning.** Substrate's mental model stays as it is, and the record keeps being an append-only, sequence-numbered event stream. One additive frame tag (`ModelReplyFragment`, stage SV) is the only vocabulary move; `ModelReply` and the reply rule are untouched. The "immutable substrate" layer below carries the full argument for why this honors the constraint rather than bending it.
2. **The display rate is a presentation concern.** It lives in a translation layer between the event stream and the screen, in `substrate-ui`, and never reaches the server or the record.

## The three layers, under the hood

### Provider — what each integration actually emits

Granularity differs per provider, and the design does not try to flatten it; the record carries whatever arrives, and the window paces the reveal.

- **Ollama `/api/chat` with `stream: true`** (`substrate/src/substrate/models/models.py:524`, `astream_chat`): newline-delimited JSON, one object per chunk. Each chunk's `message.content` and `message.thinking` carry deltas; the final line carries `done: true`, the token counts, and (native tools) `message.tool_calls`. A local model chunks at roughly a token; a cloud tag (`glm-5.3:cloud`) chunks coarser, several tokens each.
- **Claude Code `--output-format stream-json --verbose`** (`models.py:846`, `CliResponder.astream`; parsed in `harness_streams.py:125`, `ClaudeStreamParser`): one JSON object per line. `assistant` messages carry content parts — `text`, `thinking`, and `tool_use`; `user` messages carry `tool_result`; a closing `result` event carries the reply and usage. Block-level by default; token-level only with `--include-partial-messages`.
- **Codex `exec --json`** (`CodexJsonParser`) and **cursor-agent `--output-format stream-json`** (`CursorStreamParser`): item/tool-call events and a final reply. Item-level; the reply text is not token-streamed.

### Immutable substrate — what the record carries and how a consumer reads it live

- The record is append-only and sequence-stamped. The only live channel to any consumer is a tail of the record: the CLI `substrate tail ROOT`, and in the app the server's SSE endpoint `GET /api/session/<id>/events?since_seq=N` (`substrate-ui/server.py:6283`), which forwards each record event as an SSE frame stamped `id: <seq>`. There is no second bus; **the record is the stream.**
- The record already carries incremental frames, and the window already renders them live — for tool output. A tool's bytes arrive as `ToolProgress` events (4,225 of them in the stalled session `s_b1432e9ac0a94800936f80e4`, against 40 `ModelThinking` and 24 `ModelReply`), written as they stream, forwarded by SSE, accumulated and drawn by `substrate-ui/web/reveal/transcript/ProgressStream.tsx`. The mechanism the goal needs exists and is proven end to end.
- The one thing not streamed is the model step. `substrate/src/substrate/session/topology.py:585–658` awaits the whole model call, then yields `ModelThinking`, `ModelReply` and `ToolCall` on one timestamp. The audit of this buffering is in r1 (now in `superseded/`): four instances across the Ollama-native, Ollama-respond, and harness paths; harness reasoning is dropped entirely because `ClaudeStreamParser` never reads `thinking` parts.
- **The one difference that decides the design: `ModelReply` drives the turn; `ToolProgress` and `ModelThinking` drive nothing.** The session triggers fire on `RunStarted`, `UserMessage`, `ProducerCompleted`/`Failed`/`Cancelled`, `ToolCall`, `ToolResult`, `ModelReply`, `InterruptRequested`, `SessionEndRequested` (`topology.py:1471–1779`). None fires on `ToolProgress` or `ModelThinking`. So the `ToolProgress` precedent proves the transport — the record carries incremental frames and the window draws them live — but it does not license streaming `ModelReply`, because `ModelReply` is the one model-output struct wired to turn control. Two triggers fire on it — `RETURN_ON_REPLY` (`topology.py:1654`) and `LANGUAGE_ON_REPLY` (`:1627`) — both gated on `_final_reply` (`:1285`), which is `stop_reason != tool_use and _turn_open`, and `_turn_open` (`:1280`) is `_RETURNED_TURNS < _USER_TURNS`: one Returned per turn. The answer path always stamps `end_turn` or `wrap_up` (`:575`, `:652`); the only non-terminal `stop_reason` is `tool_use`, which forces a `ToolCall` to follow (`:642–645`). So a `ModelReply` emitted per delta returns the turn on chunk one — the turn ends, the language pass starts, `_turn_open` goes false, and the real answer never lands. There is no partial `stop_reason` the predicate lets through.
- **Streaming thinking is free; streaming reply text is a vocabulary change.** `ModelThinking` (`structs.py:70`) carries `chunk`, `offset`, `eof`, `turn_index` and `step` — a streaming-shaped frame already, no `stop_reason` and no `usage` — and the producer already splits one thinking blob into many frames above `BLOB_THRESHOLD_BYTES` (`thinking_frames`, `topology.py:136`); nothing triggers on it, and the reply rule (`is_final_reply`, `record.py:40`) ignores it. Emitting a frame per delta as it arrives, instead of one blob at the end, changes nothing in the record's meaning. Reply text cannot reuse `ModelReply` for the deltas (the trigger reason above), so it gets its own non-terminal frame, `ModelReplyFragment`, mirroring `ModelThinking`'s shape (`chunk`, `offset`, `eof`, `turn_index`, `step`) and named like the existing `PromptFragment`/`InterruptFragment` tags. Nothing triggers on it either, so it cannot move the turn. `ModelReply` stays one-per-call, terminal, carrying the full answer text, `stop_reason` and `usage`, so `is_final_reply` and `turn_replies` are untouched; the window reveals the fragments live and reconciles to `ModelReply.text` when it lands. This is a vocabulary addition under hard rule 2 — a typed proposal (§ K), ratified and version-bumped. Constraint 1 still holds in the sense the Architect set it: `ModelReply`'s meaning does not move, the record stays an append-only seq-stamped stream, and no second bus appears; the change is one additive tag, not a reshaping of the record.

### substrate-ui presentation — where the dial lives, and the seams that already exist

- **Event intake and accumulation.** `web/vm/session_controller.ts` consumes the SSE stream. Its `ToolProgress` case (lines 2047–2066) appends each chunk into a per-id buffer, `progressByCallId[key].text`, and re-renders. Its `ModelThinking` case (1948) already folds the same way — it keys by `turn:step` and grows the row with `r.text + chunk` (1963) — so thinking needs no new accumulation in the window. The rAF batch drain that folds many envelopes into one frame is sprint 524 (`batchRafId`/`draining`/`batchChunks`, lines 323–327); sprint 532 added per-batch signal accumulators on top (line 329). The accumulation buffer and the frame meter point both exist. The one piece of genuinely new window work is accumulating `ModelReplyFragment`: the `ModelReply` case (1939) today takes a whole-row string and has nothing to fold until the new frame arrives.
- **The dial's home.** `web/app/state/settings.ts` is a per-window `localStorage` store that, by its own header, "never reach[es] the server or a session's record." It already holds display-only controls — theme, font size, `toolView`, a nine-parameter `terminalType`. A streaming-rate control is the same kind of value and belongs here. Constraint 2 holds: the dial is presentation-only by construction.
- **The reveal.** The render components — `ThinkingCard.tsx`, `ModelReply.tsx` — take a text string and redraw, memoized. The new piece, and the only genuinely new one, is a reveal cursor: the controller holds the full accumulated buffer; the component shows a prefix of it; the prefix advances at the dialed rate, capped at the buffer's length. "Instant" jumps the cursor to the end each frame. "As it arrives" sets the cursor to the buffer length with no metering. "A word a second" advances one word per second, and stops at whatever has arrived. This separates arrival (the provider's cadence, recorded) from reveal (the viewer's cadence, dialed). The granularity choice — token, word, sentence, chunk — is the cursor's step unit, a presentation parameter beside the rate.

## The boundary question, answered

Every boundary the goal needs already exists:

- The split between the record and presentation: `settings.ts` is explicitly presentation-only and never touches the record.
- The buffer between arrival and display: `progressByCallId` plus the sprint-532 frame drain.
- The dial's home: `settings.ts`, beside `toolView` and `terminalType`.
- The live frame transport: the record's SSE, already carrying incremental `ToolProgress`.

Two things are missing, one per repo: substrate does not emit model output as incremental frames, and the window does not accumulate or meter model text. Neither requires a new channel or a record-model change.

## The work, in order

Each stage is one sprint of at most two files (hard rule 6). One stage, SV, changes the vocabulary; the rest do not.

**Substrate (the record gains incremental model frames — the r1 sequence, reply text added):**

- **SV — the vocabulary addition.** The `NEW_TAG_PROPOSED` for `ModelReplyFragment` in the session topology vocabulary `process/signals/session-vocabulary.md` — a new § AJ at v0.25, additive, mirroring § AI (`ModelThinking`): a non-terminal frame carrying `chunk`, `offset`, `eof`, `turn_index`, `step`, for reply-text deltas, leaving `ModelReply` (§ K) one-per-call and terminal. The Struct lands in `src/substrate/session/structs.py` beside `ModelThinking`. Ratified agent-resolved on the grounds, the top status line and § AJ added, `BLACKBOARD.md` updated (hard rule 2). The kernel vocabulary `process/signals/0.7.json` does not change — it holds only the twelve `substrate.*` lifecycle kinds. This stage precedes S1 because S1 and S3 emit the new frame; it names S1 as its consumer (the primitive-plus-consumer rule, WORKING_AGREEMENT Sprint 183). No frame is added for thinking — `ModelThinking` already serves. Files: `process/signals/session-vocabulary.md`, `src/substrate/session/structs.py`.
- **S0 — guard.** A characterization test over a real session topology, not just the producer: a fake streaming responder emits thinking and reply deltas over time, and the test asserts the turn invariant the change puts at risk — exactly one `Returned` and one language pass per turn under a streamed reply — alongside incremental arrival (frames on spread-out timestamps). This is the Rubber Duck order-violation check: the invariant is "one Returned per turn" (`_turn_open`), and a guard that grades only emission timing would pass while the turn still closed on the first reply delta. Files: a new `tests/session/` spec.
- **S1 — Ollama native tools.** A streaming assembler beside `streamed_reply` (`models.py`) consuming `astream_chat` with `tools` set, returning accumulated content, accumulated thinking, the final chunk's `tool_calls`, and usage; the native branch of `topology.py` (585–603) rewired to yield a `ModelThinking` frame per thinking delta and a `ModelReplyFragment` per reply-text delta as they arrive, then the terminal `ModelReply` (full text, `stop_reason`, `usage`) once. Files: `models.py`, `session/topology.py`.
- **S2 — Ollama respond and vision.** The respond branch (`topology.py:629`) pointed at the same assembler. Files: `session/topology.py` (and `models.py` only if the assembler needs an image argument).
- **S3 — harness reasoning and reply text.** `ClaudeStreamParser` (and Codex/cursor where the stream carries it) taught to emit thinking and interim-text items from `assistant` content parts; carried through `_harness_stream` and the model step as live `ModelThinking` and `ModelReplyFragment` frames, with the terminal `ModelReply` unchanged. Files: `models/harness_streams.py`, `session/topology.py`.

**substrate-ui (the window accumulates and meters the reveal — carded in `substrate-ui/process/planning/` when that repo takes the work):**

- **U1 — accumulate reply fragments.** Extend `session_controller.ts` to fold `ModelReplyFragment` deltas into the reply row by `turn:step`, as the `ModelThinking` case (1948) already folds thinking, and reconcile to the terminal `ModelReply.text` when it lands. Thinking needs no change; it already folds.
- **U2 — the reveal cursor.** A metered reveal between the accumulated buffer and `ThinkingCard`/`ModelReply`, advancing at a rate and step unit read from settings, capped at arrival.
- **U3 — the dial.** A streaming-rate control (and a separate thinking rate) in `settings.ts` and the settings dialog (`web/app/Dialogs.tsx`), persisted in `localStorage`, never sent to the server.

## Two limitations, named not hidden

- **Old records cannot replay their true cadence.** A record written by today's kernel stamps a turn's `ModelThinking`/`ModelReply` on one `t` — the buffered burst. The reveal cursor can pace the reveal of that text, but the moment each token arrived was never recorded and cannot be reconstructed. So "as it arrives" is impossible for records written before SV/S1–S3; "instant" is the only honest mode for them. This is the price of constraint 1: the record is not rewritten, so what it never stored stays unstored.
- **The cursor re-tokenizes below the record's grain.** The record's frames are provider chunks — multi-token on a cloud model (~2.8 tokens per chunk, measured on `glm-5.3:cloud`). A "word a second" dial subdivides a chunk into words in the window, so the cursor paces text it re-splits client-side, not record frames. The dial is a reveal rate over characters or words, not a replay of frame arrival.

## What does not change

- The kernel append cycle: it already flushes per yielded event.
- `ModelReply`'s contract: one per call, terminal, carrying the answer text, `stop_reason` and `usage`; `is_final_reply` and `turn_replies` read it unchanged. `ModelThinking` is likewise unchanged — it already repeats within a turn. The one vocabulary move is the additive `ModelReplyFragment` tag (stage SV).
- The SSE transport: it already carries incremental frames; `ToolProgress` proves it.
- The record as an append-only, sequence-stamped stream with no second bus.

## References

- Provider: `substrate/src/substrate/models/models.py` (`OllamaResponder` 278–646, `astream_chat` 524, `streamed_reply` 580, `CliResponder.astream` 846), `substrate/src/substrate/models/harness_streams.py` (parsers 105–298).
- Substrate: `substrate/src/substrate/session/topology.py` (model step 585–658, `_harness_stream` 713–853); the record SSE `substrate-ui/server.py:6283`.
- Presentation: `substrate-ui/web/vm/session_controller.ts` (ToolProgress 2047–2066, ModelReply 1939, ModelThinking fold 1948–1970, rAF drain sprint 524 at 323–327, sprint-532 signal accumulators at 329), `substrate-ui/web/reveal/transcript/ProgressStream.tsx`, `ThinkingCard.tsx`, `ModelReply.tsx`, `substrate-ui/web/app/state/settings.ts`.
- Turn lifecycle: `substrate/src/substrate/session/topology.py` (`_turn_open` 1280, `_final_reply` 1285, trigger set 1471–1779, `LANGUAGE_ON_REPLY` 1627, `RETURN_ON_REPLY` 1654, answer stop_reasons 575/652, tool_use invariant 642–645); `substrate/src/substrate/session/structs.py` (ModelThinking 70, ModelReply 57).
- Evidence and the buffering audit: `superseded/PLAN-2026-12-07-streaming-model-output-r1.md`; `process/BLACKBOARD.md`, 2026-12-07.

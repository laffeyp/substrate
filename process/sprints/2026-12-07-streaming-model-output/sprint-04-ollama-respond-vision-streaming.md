---
id: 04
status: pending
phase: 1
pass_kind: functional
---

## scope

Make the Ollama plain-respond turn stream, the same way sprint 03 made the native-tools turn stream. The non-native, non-harness branch of the session model step does one blocking `await driver.respond(...)` (`src/substrate/session/topology.py:629`) through `OllamaResponder._achat` with `stream: False`, returning the whole reply and its thinking at once, then yields them in a burst. This is the path for text-tool-mode Ollama models and for vision calls (images). Point this branch at the streaming assembler sprint 03 added to `OllamaResponder`, so thinking and reply text stream as `ModelThinking` and `ModelReplyFragment` frames, then the terminal `ModelReply`. Carry the system text and any image payloads through unchanged. Done when: the respond branch streams frames for a thinking Ollama model, vision calls still pass their images, `ModelReply` stays one-per-call terminal, sprint 02's guard stays green, and the full gate exits 0.

## prerequisites

- sprint 03 (the streaming assembler on `OllamaResponder`)

## context_files

- `../sdd-kit-3/AGENTS.md` — the working agreement (read in full).
- `../sdd-kit-3/TECHNIQUES.md` — technique #245 (streaming token boundaries as signals), #43 (behavior-preserving refactor).
- `process/WORKING_AGREEMENT.md` — Ollama bridge mapping, canonical home registry, build commands.
- `src/substrate/models/models.py` — `OllamaResponder.respond` (598, returns text + usage + thinking), the `_achat` blocking path, `astream_chat` (524), and the streaming assembler sprint 03 added (consume it here too; if it needs an `images` argument for vision, that is the one allowed `models.py` change in this sprint).
- `src/substrate/session/topology.py` — the respond branch of `_model` (the `else` path around 625–633 that calls `driver.respond(ModelRequest(...))` with `images`), `_image_payloads`, `VisionCapable`, and the shared emit region (638–658). Read `_final_reply` (1285) and `_turn_open` (1280).
- `src/substrate/session/structs.py` — `ModelThinking`, `ModelReplyFragment`, `ModelReply`.
- `process/signals/session-vocabulary.md` — § AI, § AJ, § K.
- `process/planning/2026-12-07-streaming-model-output/PLAN-2026-12-07-streaming-model-output-r2.md` — stage S2.
- `tests/session/`, the Ollama-responder tests, and sprint 02's guard spec.

## signal contract

### Emits

- `ModelThinking` — one frame per thinking delta.
- `ModelReplyFragment` — one frame per reply-text delta.
- `ModelReply` — unchanged: one per call, terminal, text + stop_reason + usage.
- `ToolCall` — unchanged, when text-tool-mode parsed a tool call from the reply.

### Consumes

- `src/substrate/session/topology.py` (the respond branch), `src/substrate/models/models.py` (the assembler).

### Invariants

- `ModelReply` stays one-per-call terminal with `stop_reason` and `usage`; fragments carry neither.
- Vision calls still pass `images` to the model; a `VisionCapable` driver receives the image payloads it does today.
- The turn returns exactly once (sprint 02's guard stays green).
- Text-tool-mode tool-call parsing (`parse_tool_call` over the reply text) is unchanged in result.

## artifact contract

### Files created

- none (a test may be added under `tests/`).

### Files modified

- `src/substrate/session/topology.py` — the respond branch of `_model` rewired to consume the streaming assembler and yield `ModelThinking` + `ModelReplyFragment` incrementally, then the terminal `ModelReply`.
- `src/substrate/models/models.py` — only if the assembler needs an `images` parameter to carry vision payloads through `astream_chat` (`_request` already accepts `images`).

### Content assertions

- `topology.py`'s respond branch no longer does a single blocking `await driver.respond(...)` for a streaming-capable Ollama responder; it consumes the assembler and yields `ModelReplyFragment`.
- Vision: when the driver is `VisionCapable` and images are present, the streamed path still passes those images (grep shows `images` reaching the assembler / `astream_chat`).
- One terminal `ModelReply` per call, `stop_reason` and `usage` intact.

### Command exit codes

- `uv run pytest tests/session -q` returns 0
- `uv run pytest <sprint 02's guard spec>` returns 0
- `uv run pytest tests/ -q -k "vision or image or ollama or respond"` returns 0 (whichever of these select real tests)
- `uv run mypy` returns 0
- `uv run ruff check .` returns 0
- `uv run ruff format --check .` returns 0

## observation contract

### Driving steps

- A session test with a fake responder exposing the streaming assembler over the respond (non-tool) path, scripted to yield thinking then content deltas then a final chunk; run one turn that ends in a plain answer (`stop_reason=end_turn`).
- A vision case: a `VisionCapable` fake that records the images it received; assert the images arrived.

### Expected record events

- Two or more `ModelThinking` and/or `ModelReplyFragment` frames with distinct offsets and non-identical timestamps, then one terminal `ModelReply`, then one `Returned`.

### Expected runtime signals

- `ModelThinking`, `ModelReplyFragment`, `ModelReply`; images delivered to the vision driver on the vision case.

## done criteria

The Ollama respond and vision turns stream reasoning and reply as frames, carry images unchanged, end with one terminal `ModelReply` and one `Returned`, with the full gate green.

## notes

- **Zero comments, zero docstrings.** Write no `#` comment lines and no docstrings (module, class, or function) in any file you touch. The code documents itself; if a piece needs a comment to be understood, rewrite the piece. The only `#` lines allowed are the two-line SPDX license header a new file requires and `# type:`/`# noqa:` pragmas a line genuinely needs. Assert failure messages stay. If an existing function you edit already has a docstring, leave that peer's docstring; do not add new ones.
- This is the smaller twin of sprint 03: the hard work (the assembler) is done; this points a second branch at it. Keep it to the respond branch; do not touch the native branch sprint 03 already converted.
- The only sanctioned `models.py` change here is adding `images` to the assembler if vision needs it; everything else is `topology.py`.
- Rubber Duck Pass at close: confirm the vision path still delivers images (missing-pair / payload-anomaly), and one `Returned` holds (order-violation).

## self-review checklist

- [ ] Scope names one verifiable property: respond + vision stream frames, images intact, one `Returned`.
- [ ] `context_files` covers the respond branch, the assembler, vision helpers, the tests.
- [ ] Emits references only real session-vocabulary tags.
- [ ] Artifact contract is gradable; vision assertion concrete.
- [ ] Observation contract present (functional, behavior-touching).
- [ ] ≤2 source files, one concept (the respond branch, plus the optional one-argument assembler change).

# Streaming model output — roadmap r1

*2026-12-07. The sprint sequence for the design in `PLAN-2026-12-07-streaming-model-output-r2.md`. Method: `../sdd-kit-3/AGENTS.md`. Supervisor-builder: the Supervisor (this session) composes and grades each card; each builder is a fresh Sonnet agent whose only context is `../sdd-kit-3/AGENTS.md` plus its sprint card and the files the card's `context_files` name. Every builder writes zero comments and zero new docstrings — self-documenting code is the standard, and a piece that needs a comment is rewritten until it does not; only the mandated SPDX header and necessary `# type:`/`# noqa:` pragmas are exempt. Cards live in `../../sprints/2026-12-07-streaming-model-output/`, numbered from `sprint-01`.*

## Scope

Model output — reasoning and reply text — reaches the window as it is generated, across every driver, paced by a display rate the viewer sets. The record keeps its meaning; the display rate is presentation-only and never reaches the record. The audit and the layer map are in the plan (r2); the buffering defect is recorded in `process/BLACKBOARD.md`, 2026-12-07.

## The two repos

The work spans substrate and substrate-ui. Substrate makes the record carry incremental model frames; substrate-ui accumulates and meters them behind a dial. This roadmap carries the substrate cards (01–05) in full. The window cards (U1–U3) are listed for sequencing and will be carded in `substrate-ui/process/planning/` when that repo takes the work — they depend on substrate emitting the frames, so none dispatches before sprint 05 closes.

## The sequence

| # | Card | pass_kind | Files | Depends on | What it lands |
|---|---|---|---|---|---|
| 01 | SV — the `ModelReplyFragment` tag | architecture | `process/signals/session-vocabulary.md`, `src/substrate/session/structs.py` | none | § AJ at v0.25, additive; the frozen Struct beside `ModelThinking`. Names 03 as its consumer. |
| 02 | S0 — the turn-invariant guard | functional | a new `tests/session/` spec | none | A characterization test over a real session topology: exactly one `Returned` and one language pass per turn under a streamed reply, plus incremental arrival. Fails nothing today; guards 03–05. |
| 03 | S1 — Ollama native-tools streaming | functional | `src/substrate/models/models.py`, `src/substrate/session/topology.py` | 01, 02 | The streaming assembler over `astream_chat` with tools; the native branch (topology.py:585–603) emits `ModelThinking` per thinking delta and `ModelReplyFragment` per reply delta, then the terminal `ModelReply` once. |
| 04 | S2 — Ollama respond and vision streaming | functional | `src/substrate/session/topology.py` (and `models.py` only if the assembler needs an image argument) | 03 | The respond branch (topology.py:629) drives the same assembler; text-tool-mode and vision calls stream. |
| 05 | S3 — harness reasoning and reply text | functional | `src/substrate/models/harness_streams.py`, `src/substrate/session/topology.py` | 01, 02 | `ClaudeStreamParser` (and Codex/cursor where the stream carries it) emits thinking and interim-text items from `assistant` content parts; `_harness_stream` and the model step carry them as live `ModelThinking` and `ModelReplyFragment`; terminal `ModelReply` unchanged. |
| U1 | accumulate reply fragments (substrate-ui) | — | `web/vm/session_controller.ts` | 05 | Fold `ModelReplyFragment` into the reply row by `turn:step`, as the `ModelThinking` case (1948) already folds thinking; reconcile to `ModelReply.text` at end. |
| U2 | the reveal cursor (substrate-ui) | — | `web/reveal/transcript/` | U1 | A metered reveal between the accumulated buffer and `ThinkingCard`/`ModelReply`, advancing at a rate and step unit from settings, capped at arrival. |
| U3 | the display-rate dial (substrate-ui) | — | `web/app/state/settings.ts`, `web/app/Dialogs.tsx` | U2 | A streaming-rate control and a separate thinking rate, persisted in `localStorage`, never sent to the server. |

## Dispatch order and parallelism

01 and 02 have no dependencies and run first, in parallel (disjoint files: the vocabulary and structs versus a new test file). 03 depends on both; 05 depends on both and is file-disjoint from 03 (`harness_streams.py` + the harness branch of `topology.py` versus the native branch), so 03 and 05 may run in parallel worktrees (CT-3) with a merge of `topology.py` at integration — or sequentially if the `topology.py` overlap is judged too close. 04 follows 03. Each substrate card closes under the dual contract and the Rubber Duck Pass before the next dispatches; the window cards wait for 05.

## The guard is the spine

S0 (sprint 02) encodes the one invariant the change risks: one `Returned` per turn (`_turn_open`, topology.py:1280). `ModelReply` drives two turn-control triggers (`RETURN_ON_REPLY` 1654, `LANGUAGE_ON_REPLY` 1627) gated on `_final_reply` (1285); `ModelReplyFragment` and `ModelThinking` drive none. Every streaming card (03, 05) keeps S0 green; a card that returns the turn on the first delta fails it. This is the Rubber Duck order-violation check made mechanical.

## Done

The sequence is done when a `glm-5.3:cloud` turn and a `claude` harness turn both stream their reasoning and reply into the record as frames (03, 05), the guard holds (02), and the window reveals them at the dialed rate (U1–U3). The first measurable proof: a session record whose `ModelThinking`/`ModelReplyFragment` frames carry spread-out timestamps within a turn, where today they share one.

## References

- Design and audit: `PLAN-2026-12-07-streaming-model-output-r2.md` (r1 in `superseded/`).
- Vocabulary: `process/signals/session-vocabulary.md` (v0.24; § K `ModelReply`, § AI `ModelThinking`).
- Code: `src/substrate/session/topology.py`, `src/substrate/models/models.py`, `src/substrate/models/harness_streams.py`, `src/substrate/session/structs.py`, `src/substrate/session/record.py`; window `substrate-ui/web/vm/session_controller.ts`, `substrate-ui/web/app/state/settings.ts`.

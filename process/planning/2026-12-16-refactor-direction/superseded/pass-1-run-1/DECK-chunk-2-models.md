# DECK: pass 1, chunk 2 — `src/substrate/models/`

*2026-12-17. Checklist items A1–A5, B4 and C for the 16 tracked files under `src/substrate/models/`. Written against substrate `fbddbee4` and substrate-ui `ca6087b5`. Card block 369–398. Cards 369–391 are written, in `cards/`; 392–398 and the rows after them are listed and not written (section "Not written"). Every card was typed by this supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. No source file was edited, nothing was committed, and `process/BLACKBOARD.md` was not written.*

## Files read

In full, each with `cat -n` or `Read`:

- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `pass-1/CHUNKS.md`; `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`.
- `pass-1/DECK-chunk-1.md` lines 1–55 (state, direction-25 edit, layout) and 431–451 ("Settled", 1–16); line 743–760 for the reading order; card `sprint-010` and the steps of `sprint-003` for the card form.
- The 15 text files of the chunk: `models/__init__.py` (10 lines), `command_line/__init__.py` (2), `command_line/responder.py` (269), `command_line/stream_parsers.py` (318), `deterministic_responder.py` (35), `ensemble_responder.py` (35), `model_call.py` (57), `model_capabilities.py` (60), `ollama/__init__.py` (2), `ollama/connection.py` (132), `ollama/introspection.py` (30), `ollama/responder.py` (258), `rate_limit.py` (123), `token_count.py` (43), `tokenizers/LICENSE` (11).
- `tokenizers/claude-tokenizer.json` (1,774,213 bytes) was not read as text: it is a Hugging Face tokenizer file (top-level keys `version`, `truncation`, `padding`, `added_tokens`, `normalizer`, `pre_tokenizer`, `post_processor`, `decoder`, `model`, read with `json.load`). No card edits it; 380 copies it byte for byte and 382 removes the old copy.

Read at one fact each (K4):
- `pyproject.toml` lines 4–6 and 66–67 (hatchling; the wheel packs `src/substrate` whole), 125–156 (ruff: no isort rule; `W505` at 100 columns), 157–160 (mypy strict, `files = ["src/substrate"]`), 238–270 (import-linter contracts naming `substrate.models`).
- `src/substrate/exceptions.py` lines 1–40 and `grep '^class'` over every `exceptions.py` (chunk 1 kept `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`, `EmbeddedRunFailed`, `InnerRootRequired` without the `Error` suffix); `src/substrate/runtime/exceptions.py`, `src/substrate/topology/__init__.py` (the statement form).
- `tests/agents/models/test_rate_limit.py` lines 110–125, 170–180, 270–305 and `tests/agents/models/test_ollama_connection.py` lines 40–50 (the `asyncio` patches; Settled M3).

Baseline: `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models tests/agents/test_token_count.py -q -p no:cacheprovider` at `fbddbee4`: `125 passed, 3 skipped`, exit 0.

## Inventory

### Concerns (plan, pass 1)

- "No empty files … An `__init__.py` that holds only a license header or a docstring holds nothing, so it counts as empty. A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`."
- "Names that say what the thing is": `models/` — "language-model adapters … docstring says 'substrate.agents'" — "Named for language models, organized by provider: Ollama and the rest". Comment 20 (`models/__init__.py`), pass 1.
- "exceptions … `models/` (5) … One exceptions module per package." PEP 8: "use the suffix 'Error' on your exception names".
- "Docstrings … Each file opens with one plain sentence"; the gate: "Every module docstring opens with one plain sentence."
- Part code outside its part's home (the rule: the parts are the only parts).

### Searches (all at substrate `fbddbee4`)

**A. Empty and header-only files.** For each `git ls-files src/substrate/models`: zero bytes, or a `.py` file whose AST body holds nothing but a docstring (Python `ast.parse`, typed inline per file). Output:

```
NO-CODE src/substrate/models/__init__.py
NO-CODE src/substrate/models/command_line/__init__.py
NO-CODE src/substrate/models/ollama/__init__.py
```

No zero-byte file.

**B. Module docstrings.** For each tracked `.py`, `ast.get_docstring`, matched case-insensitively against `stage [0-9]|sprint [0-9]|§|round [0-9]|decision|amendment|r[0-9]+:|wave|DESIGN-|K[0-9]{3}`; `NONE` where there is no docstring. Output:

```
ok    src/substrate/models/__init__.py
NONE  src/substrate/models/command_line/__init__.py
NONE  src/substrate/models/command_line/responder.py
CITES src/substrate/models/command_line/stream_parsers.py
NONE  src/substrate/models/deterministic_responder.py
ok    src/substrate/models/ensemble_responder.py
NONE  src/substrate/models/model_call.py
NONE  src/substrate/models/model_capabilities.py
NONE  src/substrate/models/ollama/__init__.py
NONE  src/substrate/models/ollama/connection.py
NONE  src/substrate/models/ollama/introspection.py
NONE  src/substrate/models/ollama/responder.py
CITES src/substrate/models/rate_limit.py
CITES src/substrate/models/token_count.py
```

Paths named in docstrings, checked with `ls` from the workspace root: `substrate-ui/process/planning/2026-11-12-continue-a-session/RESEARCH-2026-11-14-token-counting.md` exists; `substrate-ui/process/planning/evidence-2026-10-10-harness-streams/` does not; `substrate/src/substrate/agents` does not (the `substrate.agents` of `models/__init__.py`, line 3, found by reading, A4).

**C. Exception classes.** `git grep -nE '^class [A-Za-z_]+\(([A-Za-z_]*Error|[A-Za-z_]*Exception|Exception|RuntimeError|ValueError)\)' -- src/substrate/models`:

```
src/substrate/models/command_line/stream_parsers.py:71:class HarnessStreamError(RuntimeError):
src/substrate/models/model_call.py:39:class ProviderStatusError(RuntimeError):
src/substrate/models/model_capabilities.py:12:class IntrospectionUnavailable(Exception):
src/substrate/models/model_capabilities.py:16:class ContextLengthUnknown(Exception):
src/substrate/models/ollama/connection.py:28:class _ServerError(Exception):
src/substrate/models/rate_limit.py:65:class ProviderRateLimited(RuntimeError):
```

A first run with `\w` in the pattern printed nothing (`git grep -E` takes POSIX classes); it was rerun as above.

**D. Part code outside its home.** `git grep -nE 'from \.\.\.?(producer|event|bus|view|predicate|trigger|route|termination|topology|record)|import substrate\.(producer|event|bus|view|trigger|route|topology)' -- src/substrate/models`: no output. Reading the 13 modules (A4) found no Producer, Event, View, Predicate, Trigger, Route or TerminationPolicy code: they are adapters a Producer body calls.

**E. Names against PEP 8.** `git grep -nE '^class [a-z_]|^ *def [A-Z]|^[a-z_]+[A-Z][A-Za-z_]* *[:=]' -- 'src/substrate/models/*.py'` printed only private names (`_Parser`, `_CODEX_ITEM_COMPLETED`, `_CODEX_ITEM_FAILED`, `_CODEX_TOOL_ITEMS`, `_PARSERS`, `_LONGEST_WAIT`, `_ServerError`, `_TOKENIZER_FILE`), each a PEP 8 form. Exception names without `Error`: `git grep -nE '^class [A-Za-z_]+\(' -- src/substrate/models | grep -E 'Exception\)|Error\)' | grep -vE '^[^:]+:[0-9]+:class [A-Za-z_]*Error\('`:

```
src/substrate/models/model_capabilities.py:12:class IntrospectionUnavailable(Exception):
src/substrate/models/model_capabilities.py:16:class ContextLengthUnknown(Exception):
src/substrate/models/rate_limit.py:65:class ProviderRateLimited(RuntimeError):
```

The package name `models`: found by reading (A4), NOTE 20 and the plan's row.

**I-5. Names importers take from each old path.** In substrate and in substrate-ui, every `from substrate.models… import …` and `from ...models… import …` statement with its continuation lines (`git grep -hE -A12`), names collected per module path:

```
substrate.models.command_line.responder: CommandLineResponder
substrate.models.command_line.stream_parsers: CLAUDE_STREAM_JSON CODEX_JSON CURSOR_STREAM_JSON ClaudeStreamParser HarnessStreamError StreamToolCall StreamToolResult StreamUsage parser_for StreamText StreamThinking StreamReply
substrate.models.deterministic_responder: DeterministicResponder
substrate.models.ensemble_responder: EnsembleResponder
substrate.models.model_call: ModelRequest ModelResponse joined_prompt ModelUsage ProviderStatusError Responder
substrate.models.model_capabilities: CommandMetadata ContextLengthUnknown IntrospectionUnavailable ModelIntrospection StreamingResponder ToolCallingResponder VisionCapable
substrate.models.ollama.connection: ollama_base_url post_chat show_model stream_chat
substrate.models.ollama.responder: ollama_think_field OllamaResponder ToolStreamEvent
substrate.models.rate_limit: OllamaQuota ProviderQuota ProviderRateLimited RateLimitedResponder SemaphorePool
substrate.models.token_count: CLAUDE_FACTOR count_tokens
```

Plus `parse_retry_after` (imported by `ollama/connection.py` inside the package), kept in the `model_call` re-export.

**I-6. Paths substrate-ui imports.** `git grep -hoE 'substrate\.models(\.[a-z_]+)*' -- '*.py' | sort | uniq -c` in substrate-ui:

```
   8 substrate.models
   7 substrate.models.command_line.responder
   6 substrate.models.command_line.stream_parsers
  61 substrate.models.deterministic_responder
  17 substrate.models.model_call
   7 substrate.models.model_capabilities
   3 substrate.models.ollama.connection
  24 substrate.models.ollama.responder
   8 substrate.models.token_count
```

The eight bare `substrate.models` are strings in `process/planning/…/derive_inventory.py` files (`git grep -nE "['\"]substrate\.models"`), not imports. substrate-ui imports neither `ensemble_responder`, `rate_limit` nor `ollama.introspection`.

**I-7. Importers in this repository.** `git grep -lE '(from|import) substrate\.models|from \.+models' -- '*.py' ':!src/substrate/models'`: 94 files (listed under "Not written"). String patches of a models path: `git grep -nE "patch\(\s*['\"]substrate\.models|setattr\(\s*['\"]substrate\.models"`:

```
tests/agents/models/test_ollama_connection.py:46:    monkeypatch.setattr("substrate.models.ollama.connection.asyncio.sleep", fake)
tests/agents/models/test_rate_limit.py:278:    monkeypatch.setattr("substrate.models.rate_limit.asyncio.sleep", fake_sleep)
tests/agents/models/test_rate_limit.py:303:    monkeypatch.setattr("substrate.models.rate_limit.asyncio.sleep", fake_sleep)
```

and, by reading, `test_rate_limit.py:116-119` and `:173-176` (`import substrate.models.rate_limit as rl_module`; `rl_module.asyncio.sleep = …`). Non-Python files naming the path: `git grep -lE 'substrate[./]models' -- docs process/WORKING_AGREEMENT.md README.md CHANGELOG.md`: `docs/adding-a-topology.md`, `docs/api.md`, `docs/architecture/public-api-migration.md`, `docs/tool-loop/tool-loop-agent.md`, `docs/tutorial.md`; and `pyproject.toml` lines 243, 255, 261, 268. No run record (`*.jsonl`, `manifest.json`) names the path.

### Instances

| Id | Where | What |
| --- | --- | --- |
| E1 | `models/__init__.py` | header, docstring and NOTE 20 only (search A) |
| E2 | `models/ollama/__init__.py` | licence header only (A) |
| E3 | `models/command_line/__init__.py` | licence header only (A) |
| D1 | `rate_limit.py:3-25` | docstring cites `design DESIGN-2026-08-11` and a dated run (B) |
| D2 | `token_count.py:3-16` | docstring cites `§ AG, K352` (B) |
| D3 | `command_line/stream_parsers.py:3-16` | docstring cites `§ Q` and a path that does not exist (B) |
| D4 | `deterministic_responder.py` | no docstring (B) |
| D5 | `model_call.py` | no docstring (B) |
| D6 | `model_capabilities.py` | no docstring (B) |
| D7 | `ollama/connection.py` | no docstring (B) |
| D8 | `ollama/introspection.py` | no docstring (B) |
| D9 | `ollama/responder.py` | no docstring (B) |
| D10 | `command_line/responder.py` | no docstring (B) |
| D11 | `models/__init__.py:3` | docstring names `substrate.agents`, which does not exist (A4) |
| X1 | `model_call.py:39` | `ProviderStatusError` outside an exceptions module (C) |
| X2 | `model_capabilities.py:12` | `IntrospectionUnavailable` (C) |
| X3 | `model_capabilities.py:16` | `ContextLengthUnknown` (C) |
| X4 | `rate_limit.py:65` | `ProviderRateLimited` (C) |
| X5 | `command_line/stream_parsers.py:71` | `HarnessStreamError` (C) |
| X6 | `ollama/connection.py:28` | `_ServerError`, private (C); Settled M2 |
| P1 | `model_capabilities.py:12` | `IntrospectionUnavailable` lacks `Error` (E); Settled M5 |
| P2 | `model_capabilities.py:16` | `ContextLengthUnknown` lacks `Error` (E); Settled M5 |
| P3 | `rate_limit.py:65` | `ProviderRateLimited` lacks `Error` (E); Settled M5 |
| M1 | `src/substrate/models/` | the package's name and layout (A4; plan row; NOTE 20) |
| N20 | `models/__init__.py:6-10` | NOTE 20, the Architect's comment 20 (plan: pass 1) |

`ensemble_responder.py`'s docstring (lines 3–7) cites nothing and opens with a sentence; it is not an instance. Search D found none.

### Order (A5)

The import graph inside the package, from the import lines read: `model_call` imports nothing of the package; `model_capabilities`, `deterministic_responder`, `ensemble_responder` and `rate_limit` import `model_call`; `token_count` and `command_line/stream_parsers` import nothing of it; `ollama/connection` imports `model_call` and `model_capabilities`; `ollama/introspection` imports `model_capabilities` and `connection`; `ollama/responder` imports `model_call`, `introspection` and `connection`; `command_line/responder` imports `model_call` and, inside methods, `stream_parsers`. The new exceptions modules come first (they import nothing), then each module moves after the modules it imports, then the package statements, then the old packages' statements, then the importers, then the removals.

## The cards, in order

Kinds are the checklist's (B3). "Prerequisites" names cards whose result the card's text or commands depend on.

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 369 | language-models-package-and-exceptions-module | move (new home) | `language_models/__init__.py`, `language_models/exceptions.py` (created) | — |
| 370 | model-call-and-capabilities-take-their-exceptions-from-the-exceptions-module | move (old reduced) | `models/model_call.py`, `models/model_capabilities.py` | 369 |
| 371 | rate-limit-takes-its-exceptions-from-the-exceptions-module | move (old reduced) | `models/rate_limit.py` | 369 |
| 372 | ollama-connection-and-introspection-import-the-exceptions-module | retarget | `models/ollama/connection.py`, `models/ollama/introspection.py` | 369, 370 |
| 373 | command-line-package-and-exceptions-module | move (new home) | `language_models/command_line/__init__.py`, `…/exceptions.py` (created) | 369 |
| 374 | stream-parsers-take-harness-stream-error-from-the-exceptions-module | move (old reduced) | `models/command_line/stream_parsers.py` | 373 |
| 375 | move-model-call-into-language-models | move | `language_models/model_call.py` (created), `models/model_call.py` | 369, 370 |
| 376 | move-model-capabilities-into-language-models | move | `language_models/model_capabilities.py` (created), `models/model_capabilities.py` | 370, 375 |
| 377 | move-deterministic-responder-into-language-models | move | `language_models/deterministic_responder.py` (created), `models/deterministic_responder.py` | 375 |
| 378 | move-ensemble-responder-into-language-models | move | `language_models/ensemble_responder.py` (created), `models/ensemble_responder.py` | 375 |
| 379 | rate-limit-at-its-new-place | move (new place; old kept whole) | `language_models/rate_limit.py` (created) | 369, 371, 375 |
| 380 | tokenizer-files-at-their-new-place | move (new place) | `language_models/tokenizers/claude-tokenizer.json`, `…/LICENSE` (created) | 369 |
| 381 | move-token-count-into-language-models | move | `language_models/token_count.py` (created), `models/token_count.py` | 380 |
| 382 | remove-the-old-tokenizer-files | remove | `models/tokenizers/claude-tokenizer.json`, `models/tokenizers/LICENSE` | 380, 381 |
| 383 | ollama-package-and-connection-at-the-new-place | move (new place; old kept whole) | `language_models/ollama/__init__.py`, `…/connection.py` (created) | 369, 372, 375 |
| 384 | move-ollama-introspection-into-language-models | move | `language_models/ollama/introspection.py` (created), `models/ollama/introspection.py` | 372, 383 |
| 385 | move-ollama-responder-into-language-models | move | `language_models/ollama/responder.py` (created), `models/ollama/responder.py` | 375, 383, 384 |
| 386 | move-stream-parsers-into-language-models | move | `language_models/command_line/stream_parsers.py` (created), `models/command_line/stream_parsers.py` | 373, 374 |
| 387 | move-command-line-responder-into-language-models | move | `language_models/command_line/responder.py` (created), `models/command_line/responder.py` | 375, 386 |
| 388 | language-models-init-states-its-parts | fold (statement) | `language_models/__init__.py` | 369, 375–379, 381, 385, 387 |
| 389 | ollama-and-command-line-inits-state-their-parts | fold (statement) | `language_models/ollama/__init__.py`, `language_models/command_line/__init__.py` | 373, 383–387 |
| 390 | models-init-re-exports-language-models | move (old statement) | `models/__init__.py` | 388 |
| 391 | old-ollama-and-command-line-inits-re-export | move (old statements) | `models/ollama/__init__.py`, `models/command_line/__init__.py` | 389 |

All paths are under `src/substrate/`. When 391 closes, `substrate.language_models` holds every module and both subpackages, each `__init__.py` of both trees imports and lists its names, the five public exceptions live in the two exceptions modules, and every old path still works. The old `models/rate_limit.py` and `models/ollama/connection.py` are whole copies until rows 393, 394 and their removals run.

### Not written: 392–398, and the rows past the block

Each row below is a card still to write, from its files read in full. A retarget row changes each `substrate.models.` import of its files to `substrate.language_models.`, takes exception names from `substrate.language_models.exceptions` or `substrate.language_models.command_line.exceptions`, and changes `"substrate.models.…"` patch strings to the new path. Every row after 391 needs 391; the removals need the retargets named.

| Card | Kind | Files | Prerequisites |
| --- | --- | --- | --- |
| 392 | retarget (config) | `pyproject.toml` lines 243, 255, 261, 268: `substrate.language_models` beside `substrate.models` in the four import-linter contracts; `lint-imports` | 391 |
| 393 | retarget | `tests/agents/models/test_rate_limit.py` (lines 12–13, 116, 173, 278, 303), `tests/agents/models/test_respond_seam.py` | 391 |
| 394 | retarget | `tests/agents/models/test_ollama_connection.py` (line 46 and its imports), `tests/agents/models/test_ollama_context_tokens.py` | 391 |
| 395 | retarget | `tests/agents/models/test_capability_protocols.py`, `test_metadata_probes.py` | 391 |
| 396 | retarget | `tests/agents/models/test_command_line_and_ollama_responders.py`, `test_command_line_prompt_on_standard_input.py` | 391 |
| 397 | retarget | `tests/agents/models/test_command_line_responder_cancel.py`, `test_command_line_responder_errors.py` | 391; card 095 changed the second (chunk 1) |
| 398 | retarget | `tests/agents/models/test_command_line_responder_working_folder.py`, `test_ensemble.py` | 391 |
| +1 | retarget | `tests/agents/models/test_metering.py`, `test_model_request.py` | 391; 095, 183 changed the first |
| +2 | retarget | `tests/agents/models/test_ollama_reasoning_effort.py`, `test_ollama_request.py` | 391 |
| +3 | retarget | `tests/agents/models/test_ollama_stream.py`, `test_ollama_stream_tools.py` | 391 |
| +4 | retarget | `tests/agents/models/test_responder_protocol.py`, `test_stream_parsers.py` | 391 |
| +5 | retarget | `tests/agents/models/test_stream_parsers_reasoning.py`, `test_system_channel_requests.py` | 391 |
| +6 | retarget | `tests/agents/patterns/test_code_review.py`, `test_coding_flow.py` | 391 |
| +7 | retarget | `tests/agents/patterns/test_coding_flow_drafter_failure.py`, `tests/agents/test_token_count.py` | 391 |
| +8 | retarget | `tests/agents/tool_loop/test_model_step_wrap_up.py`, `test_tool_loop.py` | 391 |
| +9 | retarget | `tests/examples/conversation/test_conversation_engine.py`, `test_instruments_grader.py` | 391 |
| +10 | retarget | `tests/examples/spec_references/test_reference_topologies.py`, `tests/examples/test_pair_coding.py` | 391 |
| +11 | retarget | `tests/examples/test_real_model_demos.py`, `test_recursive_decomposition.py` | 391 |
| +12 | retarget | `tests/examples/test_recursive_decomposition_declared.py`, `test_topology_pressure.py` | 391 |
| +13 | retarget | `tests/examples/test_topology_replay.py`, `tests/kernel/test_typed_topology.py` | 391; 092, 121 changed the second |
| +14 | retarget | `tests/support/frozen_model_calls.py`, `tests/support/model_call_stubs.py` | 391 |
| +15 | retarget | `tests/support/typed_ensemble.py`, `tests/test_installed_public_examples.py` | 391; 229 (chunk 2, examples) changes the second |
| +16 | retarget | `research/tests/assay/test_assay_control_plane.py`, `test_assay_grader_error_and_qualifiers.py` | 391; 106 changed both |
| +17 | retarget | `research/tests/assay/test_assay_realmodel.py`, `research/tests/swebench/solver/test_swebench_localize.py` | 391 |
| +18 | retarget | `research/tests/swebench/solver/test_swebench_repair.py`, `test_swebench_repair_topology_dual_mode.py` | 391 |
| +19 | retarget | `research/tests/swebench/solver/test_swebench_solver.py`, `research/tests/swebench/test_assay_swebench_host.py` | 391 |
| +20 | retarget | `research/tests/swebench/test_assay_swebench_suite.py`, `research/scripts/agency_assay.py` | 391 |
| +21 | retarget | `research/scripts/assay_container_run.py`, `assay_host_run.py` | 391 |
| +22 | retarget | `research/scripts/assay_swebench_run.py`, `flask_solve.py` | 391 |
| +23 | retarget | `research/scripts/solve_instance.py`, `research/swebench/arms.py` | 391 |
| +24 | retarget | `research/swebench/confirmatory.py`, `container_agent.py` | 391 |
| +25 | retarget | `research/swebench/host.py`, `matrix.py` | 391 |
| +26 | retarget | `research/swebench/solve_and_grade.py`, `research/swebench/solver/assemble.py` | 391 |
| +27 | retarget | `research/swebench/solver/localize.py`, `repair.py` | 391 |
| +28 | retarget | `scripts/eval_agent_models.py`, `scripts/gen_walkthrough_records.py` | 391 |
| +29 | retarget | `scripts/run_tool_agent.py` | 391 |
| +30 | retarget | `src/substrate/examples/adversarial_pair.py`, `best_of_n_verified.py` | 391; Cross-package |
| +31 | retarget | `src/substrate/examples/ci_configurations.py`, `code_evolution.py` | 391; Cross-package |
| +32 | retarget | `src/substrate/examples/conversation/engine.py`, `instruments/common_ground.py` | 391; Cross-package |
| +33 | retarget | `src/substrate/examples/conversation/instruments/grader.py`, `instruments/repair.py` | 391; Cross-package |
| +34 | retarget | `src/substrate/examples/fanout_review.py`, `natural_conversation.py` | 391; Cross-package |
| +35 | retarget | `src/substrate/examples/pair_coding.py`, `recursive_decomposition.py` | 391; Cross-package |
| +36 | retarget | `src/substrate/examples/research_sweep.py`, `spec_references/ensemble.py` | 391; Cross-package |
| +37 | retarget | `src/substrate/examples/spec_references/pipeline.py`, `walkthrough.py` | 391; Cross-package |
| +38 | retarget | `src/substrate/examples/tool_loop/calculator.py`, `src/substrate/testing_support/harness_stream_replay.py` | 391; Cross-package |
| +39 | retarget | `src/substrate/testing_support/responders.py`, `src/substrate/tools/record_tools.py` | 391; Cross-package |
| +40 | retarget | `src/substrate/topologies/best_of_n/__init__.py`, `code_review/__init__.py` (relative `...models.`) | 391; Cross-package |
| +41 | retarget | `src/substrate/topologies/code_review/ci_configuration.py`, `coding_flow/__init__.py` (relative) | 391; Cross-package |
| +42 | retarget | `src/substrate/topologies/tool_loop/model_step.py` | 391; Cross-package |
| +43 | remove | `src/substrate/models/ensemble_responder.py`, `src/substrate/models/ollama/introspection.py` | 398, +4 … every retarget naming either (`test_ensemble.py`, `test_respond_seam.py`); 385 |
| +44 | remove | `src/substrate/models/rate_limit.py` | 393, +23, +24, +25, 394 (`test_ollama_connection.py` imports it) |
| +45 | move (old reduced) | `src/substrate/models/ollama/connection.py` becomes a re-export of `ollama_base_url`, `post_chat`, `show_model`, `stream_chat`, `is_ollama_cloud_model` | 394 |
| +46 | retarget (docs) | `docs/api.md`, `docs/tutorial.md` | 391 |
| +47 | retarget (docs) | `docs/adding-a-topology.md`, `docs/tool-loop/tool-loop-agent.md` | 391 |
| +48 | retarget (docs) | `docs/architecture/public-api-migration.md`, `process/WORKING_AGREEMENT.md` (canonical home registry rows for the models homes; deck chunk 1, correction 3 under "Chunk 1d corrections", left them to this chunk) | 391 |

Rows +1 to +48 need card numbers outside 369–398.

### Numbers given (2026-12-17)

Rows 392–398 and +1 to +24 are written as cards 501–531, in deck order, each from its files read in full at `fbddbee4`. Their files are as at `fbddbee4` except where a pending card changes them first: `pyproject.toml` (361, 487; card 501 quotes lines as they leave it), `tests/test_installed_public_examples.py` (229; card 522), `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (494; card 523). Each names those cards as prerequisites. `research/swebench/confirmatory.py` line 15 is changed in place by the unwritten card 499 (evaluation deck); card 531 changes line 31 only and does not depend on it. Numbers 532–560 are unused.

| Row | Card | Slug |
| --- | --- | --- |
| 392 | 501 | import-contracts-name-language-models |
| 393 | 502 | rate-limit-and-respond-seam-tests-import-language-models |
| 394 | 503 | ollama-connection-and-context-tokens-tests-import-language-models |
| 395 | 504 | capability-protocols-and-metadata-probes-tests-import-language-models |
| 396 | 505 | command-line-and-ollama-responders-and-standard-input-tests-import-language-models |
| 397 | 506 | command-line-responder-cancel-and-errors-tests-import-language-models |
| 398 | 507 | working-folder-and-ensemble-tests-import-language-models |
| +1 | 508 | metering-and-model-request-tests-import-language-models |
| +2 | 509 | ollama-reasoning-effort-and-request-tests-import-language-models |
| +3 | 510 | ollama-stream-and-stream-tools-tests-import-language-models |
| +4 | 511 | responder-protocol-and-stream-parsers-tests-import-language-models |
| +5 | 512 | stream-parsers-reasoning-and-system-channel-tests-import-language-models |
| +6 | 513 | code-review-and-coding-flow-tests-import-language-models |
| +7 | 514 | drafter-failure-and-token-count-tests-import-language-models |
| +8 | 515 | model-step-wrap-up-and-tool-loop-tests-import-language-models |
| +9 | 516 | conversation-engine-and-grader-tests-import-language-models |
| +10 | 517 | reference-topologies-and-pair-coding-tests-import-language-models |
| +11 | 518 | real-model-demos-and-recursive-decomposition-tests-import-language-models |
| +12 | 519 | recursive-decomposition-declared-and-topology-pressure-tests-import-language-models |
| +13 | 520 | topology-replay-and-typed-topology-tests-import-language-models |
| +14 | 521 | frozen-model-calls-and-model-call-stubs-import-language-models |
| +15 | 522 | typed-ensemble-and-installed-examples-test-import-language-models (also needs 229) |
| +16 | 523 | assay-control-plane-and-grader-error-tests-import-language-models (also needs 494) |
| +17 | 524 | assay-realmodel-and-swebench-localize-tests-import-language-models |
| +18 | 525 | swebench-repair-tests-import-language-models |
| +19 | 526 | swebench-solver-and-assay-host-tests-import-language-models |
| +20 | 527 | assay-swebench-suite-test-and-agency-assay-import-language-models |
| +21 | 528 | assay-container-and-host-run-scripts-import-language-models |
| +22 | 529 | assay-swebench-run-and-flask-solve-scripts-import-language-models |
| +23 | 530 | solve-instance-and-swebench-arms-import-language-models |
| +24 | 531 | confirmatory-and-container-agent-import-language-models |

Card 501 also needs 361 and 487. Each pytest count in cards 502–531 was run on the tree at `fbddbee4`; the retargets change no count. Cards 513, 518 and 524 run real-model tests that skip without Ollama; their counts are for a machine with the models present.

## Cross-package

Importers of `substrate.models` that lie in other second-half packages; each is a retarget row above (+30 to +42), to be written by whoever holds both the file and this chunk's cards, and run after 391:

- examples: `src/substrate/examples/adversarial_pair.py` (lines 36, 114, 115), `best_of_n_verified.py` (12), `ci_configurations.py` (26), `code_evolution.py` (60–62), `conversation/engine.py` (47–49), `conversation/instruments/common_ground.py` (22), `conversation/instruments/grader.py` (23), `conversation/instruments/repair.py` (20), `fanout_review.py` (15), `natural_conversation.py` (19–20), `pair_coding.py` (50), `recursive_decomposition.py` (33), `research_sweep.py` (31), `spec_references/ensemble.py` (37), `spec_references/pipeline.py` (51), `spec_references/walkthrough.py` (35–36), `tool_loop/calculator.py` (14–15).
- testing_support: `src/substrate/testing_support/harness_stream_replay.py` (8), `responders.py` (30).
- tools: `src/substrate/tools/record_tools.py` (21).
- topologies: `src/substrate/topologies/best_of_n/__init__.py` (37), `code_review/__init__.py` (35), `code_review/ci_configuration.py` (12), `coding_flow/__init__.py` (42–44), `tool_loop/model_step.py` (10–11).

Chunk-2 docstring cards for examples (269 onward, in the working tree) change some of these files; a retarget card quotes each file as those cards leave it.

## Coverage

| Instance | Card |
| --- | --- |
| E1 | 390 |
| E2, E3 | 391 |
| D1 | 379 (new place), +44 (old copy removed) |
| D2 | 381 |
| D3 | 386 |
| D4 | 377 |
| D5 | 375 |
| D6 | 376 |
| D7 | 383 (new place), +45 (old copy reduced) |
| D8 | 384 |
| D9 | 385 |
| D10 | 387 |
| D11, N20 | 390 |
| X1, X2, X3 | 369 (new home), 370 (old reduced), 372 (in-package importers) |
| X4 | 369, 371 |
| X5 | 373, 374 |
| X6 | not moved (Settled M2) |
| P1, P2, P3 | not renamed (Settled M5) |
| M1 | 369, 373, 375–389 (modules and statements); old paths 390, 391; importers 392–398, +1 … +48 |

D1 and D7 each have two cards because the module is copied, then its old copy goes (Settled M3); each card changes a different file.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record.

- **M1. The package is `substrate.language_models`; inside it, `ollama/`, `command_line/`, and the modules that need no provider at its root.** Grounds: project — NOTE 20 ("This is actually for interfacing with large language models … one is a llama, and then one is everything else") and the plan's row ("Named for language models, organized by provider: Ollama and the rest"); the code already splits `ollama/` from `command_line/`, and the six root modules (`model_call`, `model_capabilities`, `deterministic_responder`, `ensemble_responder`, `rate_limit`, `token_count`) serve every provider; SDD — hard rule 7, one home per name; practice — PEP 8 asks for "short, all-lowercase names" and discourages underscores in package names, but the package already uses them (`command_line`, `testing_support`, `spec_references`), and the plan's wording names the meaning; an abbreviation such as `llm` says less. Revisit if pass 3 folds the adapters into Producer bodies.
- **M2. One exceptions module per package: `language_models/exceptions.py` and `language_models/command_line/exceptions.py`; `ollama/` gets none.** Grounds: project — the plan's row and chunk 1, Settled 4 (`topology/exceptions.py`, `runtime/exceptions.py` beside the root module); `_ServerError` is private, raised by `_check_status` and caught by `post_chat` and `stream_chat` in the one module, as `_EventCapExceeded` is in chunk 1; SDD — hard rule 6; practice — requests `exceptions.py`, httpx `_exceptions.py`, PEP 8 on a leading underscore as "weak internal use". Bases stay as they are (`RuntimeError`, `Exception`): behavior unchanged. Revisit never.
- **M3. A new place is created before its old file shrinks when a test patches the old module's `asyncio` (rate_limit, connection), and data files are copied before they move.** Decision: 379 and 383 copy; the old file stays whole until 393 and 394 retarget the tests, then +44 removes `rate_limit.py` and +45 reduces `connection.py`. The exceptions (369/373) and the tokenizer files (380) are likewise put at the new place first, so that no card changes three files. Grounds: project — `test_rate_limit.py:116-119, 173-176, 278, 303` and `test_ollama_connection.py:46` resolve `asyncio` as an attribute of the old module, which a re-export lacks; C3, two files a card; a new package needs its `__init__.py` in the same commit as its first module; SDD — hard rule 6, code working after every card; practice — Fowler's parallel change (expand, migrate, contract). Between the cards the copied classes exist at two paths; each importer uses one path throughout, and both copies raise the one exception class. Revisit never.
- **M4. A card that creates a module at its new place writes its one-sentence description; `ensemble_responder.py` keeps its own.** Grounds: chunk 1, Settled 5 and 9; its docstring cites nothing and already opens with a sentence (search B, `ok`). Revisit never.
- **M5. `IntrospectionUnavailable`, `ContextLengthUnknown` and `ProviderRateLimited` keep their names in pass 1.** Grounds: project — plan pass 1, "Behavior unchanged; public names unchanged", and "Parallel change for public names that change", whose removal step is pass 6; chunk 1 kept `UnsupportedFrameVersion`, `ProducerNotFound`, `SequenceOutOfRange`, `EmbeddedRunFailed` and `InnerRootRequired`; SDD — the plan's pass order; practice — PEP 8, "use the suffix 'Error' on your exception names", carried out by parallel change. Revisit when the pass that changes public names is carded.
- **M6. Old paths substrate-ui imports stay as re-exports; the others go once nothing in the repository imports them.** `model_call`, `model_capabilities`, `deterministic_responder`, `token_count`, `ollama/connection`, `ollama/responder`, `command_line/responder`, `command_line/stream_parsers` and the three `__init__.py` files stay (I-6); `ensemble_responder`, `rate_limit` and `ollama/introspection` are removed (+43, +44). Grounds: chunk 1, Settled 12 and 13; the plan, "Every path substrate-ui imports keeps working". Revisit in pass 5.
- **M7. The old `models/__init__.py` re-exports the new package's names, and NOTE 20 goes in that card (390).** Grounds: the plan, "A NOTE comment is removed by the card that carries it out"; 369–389 carry out comment 20, and 390 is the card that changes its file; direction 6 forbids leaving the file header-only. Revisit never.

## Checklist C on cards 369–391

- **C1, C2, C10.** Each card has one scope paragraph naming one change and a checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract that reads "None — behavior-preserving", an observation contract, and six ticked self-review boxes.
- **C3.** At most two files change in each; 371, 374, 379, 388 and 390 change one. No card creates or changes a test file.
- **C4.** Each gives the exact old and new lines, line numbers as the earlier cards leave the file, and each new file's whole content.
- **C5.** `src/substrate/language_models` does not exist at `fbddbee4` (`ls src/substrate` lists no such entry); 369, 373, 380 and 383 check their folder is absent before creating it.
- **C6.** Every test path named exists at `fbddbee4` (`git ls-files tests/agents/models tests/agents/test_token_count.py`; `tests/examples/test_topology_replay.py`, `tests/test_installed_public_examples.py` in I-7).
- **C7, C11.** Every assertion and command exits 0 when the card holds; negative checks are written `sh -c "! grep …"`.
- **C8.** Each card runs `ruff check`, `ruff format --check` and `mypy` on its changed Python files under `src/substrate`, and the tests that import them; 380 and 382 change no Python file and run none of the three.
- **C9.** No card changes a run record by design.
- **C12.** No card removes or skips a test.

## Not done

- Cards 392–398 and rows +1 to +48 are listed, not written; none of their files except `pyproject.toml` (at the lines named) was read in full.
- The pass-1 gate checks (a hook and CI check for zero-byte files and for an `__init__.py` without an `import` and an `__all__`, chunk 1 Settled 14) are not carded here; they need every chunk-2 package to conform first.

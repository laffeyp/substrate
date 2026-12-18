# Deck: models-topologies (40 files, cards 171–196)

Written against branch `pass1-run2` at `78ed3f9a`. The group covers `src/substrate/models`, `src/substrate/testing_support` and `src/substrate/topologies`. Of the 40 files, 37 have a card and 3 meet the form. The cards also create six files: three errors modules and three `topology.py`.

## Cards

| Card | Files | Kind | Prerequisites |
| --- | --- | --- | --- |
| 171 | `models/exceptions.py` (new), `models/model_call.py` | move class, finish | none |
| 172 | `models/exceptions.py`, `models/model_capabilities.py` | move class, finish | 171 |
| 173 | `models/exceptions.py`, `models/rate_limit.py` | move class, finish | 171, 172 |
| 174 | `models/deterministic_responder.py`, `models/ensemble_responder.py` | finish | none |
| 175 | `models/command_line/exceptions.py` (new), `models/command_line/stream_parsers.py` | move class, finish | none |
| 176 | `models/command_line/responder.py`, `models/command_line/__init__.py` | finish | 175 |
| 177 | `models/ollama/introspection.py`, `models/ollama/responder.py` | finish | 171, 172 |
| 178 | `models/ollama/__init__.py`, `models/__init__.py` | finish | 171, 172, 173, 177 |
| 179 | `testing_support/assertions.py`, `testing_support/responders.py` | finish | none |
| 180 | `testing_support/background_task_start.py`, `testing_support/claude_harness_lines.py` | finish | none |
| 181 | `testing_support/claude_token_texts.py`, `testing_support/exception_repr_sites.py` | finish | none |
| 182 | `testing_support/harness_stream_replay.py`, `testing_support/tool_argument_tables.py` | finish | none |
| 183 | `testing_support/runtime_faults.py`, `testing_support/time_budget.py` | finish | 021 |
| 184 | `testing_support/tool_arguments.py`, `testing_support/__init__.py` | finish | none |
| 185 | `topologies/best_of_n/topology.py` (new), `topologies/best_of_n/__init__.py` | move, finish | 028 |
| 186 | `topologies/code_review/topology.py` (new), `topologies/code_review/__init__.py` | move, finish | 028 |
| 187 | `topologies/coding_flow/topology.py` (new), `topologies/coding_flow/__init__.py`, and the importers the move breaks: `tests/agents/patterns/test_coding_flow.py`, `test_coding_flow_declared.py`, `test_coding_flow_drafter_failure.py` | move, finish | 002, 185 |
| 188 | `topologies/coding_flow/task.py` | finish | none |
| 189 | `topologies/tool_loop/tool_runner.py`, `topologies/tool_loop/topology.py` | finish | 002, 008, 028, 114 |
| 190 | `topologies/tool_loop/__init__.py`, `topologies/__init__.py` | finish | 185, 186, 187, 189 |
| 191 | `models/token_count.py` | finish | none |
| 192 | `models/ollama/exceptions.py` (new), `models/ollama/connection.py` | move class, finish | 171, 172 |
| 193 | `topologies/best_of_n/contracts.py` | finish | none |
| 194 | `topologies/code_review/ci_configuration.py`, `topologies/code_review/__init__.py` | retarget, face | 186 |
| 195 | `topologies/coding_flow/gate.py` | finish | none |
| 196 | `docs/adding-a-topology.md` | retarget | 186, 187 |

Core card 028 defines `ViewName` in `view/definition.py`, and 021 defines `BUDGET_US` in `runtime/execution.py`.

## Error classes and the card that moves each

| Class | From | To | Card |
| --- | --- | --- | --- |
| `ProviderStatusError` | `models/model_call.py` | `models/exceptions.py` | 171 |
| `IntrospectionUnavailable` | `models/model_capabilities.py` | `models/exceptions.py` | 172 |
| `ContextLengthUnknown` | `models/model_capabilities.py` | `models/exceptions.py` | 172 |
| `ProviderRateLimited` | `models/rate_limit.py` | `models/exceptions.py` | 173 |
| `HarnessStreamError` | `models/command_line/stream_parsers.py` | `models/command_line/exceptions.py` | 175 |
| `_ServerError` | `models/ollama/connection.py` | `models/ollama/exceptions.py` | 192 |

Each class leaves its old module in the card that puts it in the new one, so it is defined once after every card. Cards 295 and 377 import `ProviderRateLimited` from its new home and wait for 173.

## Files that meet the form

`testing_support/calculator.py`, `topologies/tool_loop/events.py`, `topologies/tool_loop/model_step.py`. Checks run on the three at `78ed3f9a`: `ruff check --config ruff-form.toml` exits 0; `pytest tests/test_structure.py --runxfail` passes on each; `grep -n "_support"` finds nothing.

## Searches run

- `ruff check --config ruff-form.toml` on the three packages: 38 findings (missing docstrings, 16 imports inside functions, 3 error names without the suffix).
- `pytest tests/test_structure.py --runxfail -k "models/ or topologies/ or testing_support/"`: 27 failed, 13 passed.
- `git grep` for each error class over `src`, `tests`, `research`, `scripts`, `docs` and substrate-ui's Python.
- `git grep -E "monkeypatch\.setattr|patch\(|setattr\("` over `tests`, `research`, `scripts`: the patched targets in the group are `substrate.models.ollama.connection.asyncio.sleep` and `substrate.models.rate_limit.asyncio.sleep`. Both modules keep `import asyncio`.
- `git grep` for every import of the three packages over both repositories.
- Baseline of the covering tests, real-model tests deselected: 503 passed, 3 skipped, 3 deselected.
- A read-only comparison of every old block with its source file: each occurs once, at the line the card states. The two `models/exceptions.py` blocks in 172 and 173 quote text that 171 and 172 create.

## Three topologies leave their `__init__.py`

The form ("Package faces") says an `__init__.py` holds no topology of its own. Cards 185, 186 and 187 each `git mv` the old `__init__.py` to `topology.py` and write a face in its place. An assertion in each card compares the moved definitions with the old file's, node by node.

- **What names the old place.** `git grep` over `tests`, `research`, `scripts` and substrate-ui, for paths read from disk and for private or test-only names imported from the packages. `coding_flow`: `test_coding_flow.py:208` reads the file, `test_coding_flow_drafter_failure.py:16` imports `_drafter_body`, and `test_coding_flow.py:16–20` and `test_coding_flow_declared.py:13` import `ci_responders`; card 187 changes all four. `best_of_n` and `code_review`: none. `docs/adding-a-topology.md` names two of the files; card 196 changes it.
- **Cards 306 and 307** finish the three coding-flow tests after card 187. Their old blocks are the docstrings, above every line 187 changes, so no block or line number of theirs changes.
- **`RECORD`.** Once `ci_configuration.py` imports from `.topology`, the face can import `RECORD` from it (card 194). Python runs `code_review/__init__.py`, then `ci_configuration.py`, then `topology.py`, which imports nothing from `code_review`, so no cycle forms.
- **The run records** name a body by `__qualname__` (`runtime/run_manifest.py:56`), which the move does not change.

## Settled, with grounds

- **`httpx` in `models/ollama/connection.py`.** The three imports stay inside `post_chat`, `stream_chat` and `show_model` (lines 68, 94, 123). `pyproject.toml` declares `httpx` only in the `dev` and `openai-compat` extras, so the package must load without it (rule 9's exception; form, "Tooling, as installed"), and `ruff-form.toml` ignores `PLC0415` for this one file. `tests/agents/models/test_ollama_context_tokens.py` relies on it too: it replaces `sys.modules["httpx"]` after the module is loaded. Card 192 finishes the file.
- **What a face states.** A face names every name that code outside the package imports, tests aside, the types those names take or return, and the package's own errors, and leaves the rest out (rule 11; form, "Package faces"). An `ast` scan of every import of these packages in `src`, `research`, `scripts` and substrate-ui gave the names. A subpackage states its own names.

  | Face | Names | Left at their module path |
  | --- | --- | --- |
  | `models/` (178) | 21: 20 imported outside, and the error `ProviderStatusError` | `EnsembleResponder`, `TOKENIZER_NAME`, `parse_retry_after` |
  | `models/ollama/` (178) | 3: `OllamaResponder`, `ollama_base_url`, and `ToolStreamEvent`, which `astream_tools` yields | `context_tokens`, `is_ollama_cloud_model`, `ollama_think_field`, `post_chat`, `show_model`, `stream_chat`, `vision_capable` |
  | `models/command_line/` (176) | 9: 8 imported outside, and the error `HarnessStreamError` | `CODEX_JSON`, `CURSOR_STREAM_JSON`, `STREAM_FORMATS`, `StreamItem`, `parser_for` |
  | `topologies/` (190) | 4: the constructor of each of its four packages | none |
  | `topologies/best_of_n/` (185) | 6, unchanged, all imported outside | `VERDICTS` |
  | `topologies/code_review/` (186, 194) | 3: `DEFAULT_ROLES`, `RECORD`, `code_review_topology` | `CRITIQUES`, `CritiquePosted`, `VerdictRendered`, `ci_configuration` |
  | `topologies/coding_flow/` (187) | 8: 7 imported outside, and `GateResult`, which `run_gate` returns | `ci_responders`, `gate_environment` |
  | `topologies/tool_loop/` (190) | 15, all imported outside | `build_tool_context`, `emit_tool_progress`, `model_step`, `tool_runner` |

- **`testing_support/` lists its modules.** It is a collection of independent modules (rule 5; form, "Package faces"), so card 184 lists its twelve modules in `__all__` and imports none. Every importer in both repositories names a module. `runtime_faults.py` keeps `import pytest` at its top, because nothing but a test that asks for it loads it.
- **`gate.py` lines 104–106.** The form's `PLC0415` list names these three standard-library imports; card 195 moves them to the module top.
- **Names a face leaves out.** A face leaves out a name one of its own modules bears (rule 5; form, "Package faces"). In this group that is `model_step` and `tool_runner` in `topologies/tool_loop/` (card 190). The `__all__` of every other face in the group was compared with its package's module names, and none matches.
- **`ci_configuration` stays out of the `code_review` face.** The function bears its module's name (rule 5), and a test imports the submodule by that name.
- **The `NOTE` in `models/__init__.py` stays.** Card 178 answers its first question; the package's new name comes in pass 5 (plan, comment 20).
- **Docstrings kept.** `tool_loop/topology.py` and `tool_loop/tool_runner.py` open with one sentence and cite no history. The docstring of `coding_flow/__init__.py` opened with a label and told the history of a precursor; card 187 replaces it.

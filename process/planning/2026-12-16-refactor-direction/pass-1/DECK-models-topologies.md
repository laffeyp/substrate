# Deck: models-topologies (40 files, cards 171–192)

Written against branch `pass1-run2` at `78ed3f9a`. The group covers `src/substrate/models`, `src/substrate/testing_support` and `src/substrate/topologies`. Of the 40 files, 36 have a card that finishes them and 4 meet the form.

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
| 184 | `testing_support/tool_arguments.py`, `testing_support/__init__.py` | finish | 183 |
| 185 | `topologies/best_of_n/__init__.py`, `topologies/best_of_n/contracts.py` | finish | 028 |
| 186 | `topologies/code_review/__init__.py` | finish | 028 |
| 187 | `topologies/coding_flow/__init__.py`, `topologies/coding_flow/gate.py` | finish | 002 |
| 188 | `topologies/coding_flow/task.py` | finish | none |
| 189 | `topologies/tool_loop/tool_runner.py`, `topologies/tool_loop/topology.py` | finish | 002, 008, 028 |
| 190 | `topologies/tool_loop/__init__.py`, `topologies/__init__.py` | finish | 185–189 |
| 191 | `models/token_count.py` | finish | none |
| 192 | `models/ollama/exceptions.py` (new), `models/ollama/connection.py` | move class, finish | 171, 172 |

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

`testing_support/calculator.py`, `topologies/code_review/ci_configuration.py`, `topologies/tool_loop/events.py`, `topologies/tool_loop/model_step.py`. Checks run on the four at `78ed3f9a`: `ruff check --config ruff-form.toml` exits 0; `pytest tests/test_structure.py --runxfail` on them gives 4 passed; `grep -n "_support"` finds nothing.

## Searches run

- `ruff check --config ruff-form.toml` on the three packages: 38 findings (missing docstrings, 16 imports inside functions, 3 error names without the suffix).
- `pytest tests/test_structure.py --runxfail -k "models/ or topologies/ or testing_support/"`: 27 failed, 13 passed.
- `git grep` for each error class over `src`, `tests`, `research`, `scripts`, `docs` and substrate-ui's Python.
- `git grep -E "monkeypatch\.setattr|patch\(|setattr\("` over `tests`, `research`, `scripts`: the patched targets in the group are `substrate.models.ollama.connection.asyncio.sleep` and `substrate.models.rate_limit.asyncio.sleep`. Both modules keep `import asyncio`.
- `git grep` for every import of the three packages over both repositories.
- Baseline of the covering tests, real-model tests deselected: 503 passed, 3 skipped, 3 deselected.
- A read-only comparison of every old block with its source file: each occurs once, at the line the card states. The two `models/exceptions.py` blocks in 172 and 173 quote text that 171 and 172 create.

## Settled by the form: `RECORD` stays out of the `code_review` face

`scripts/gen_topology_records.py:34` imports `RECORD` from `topologies/code_review/ci_configuration.py`, so the form's rule puts it in the face. The face cannot import it: `ci_configuration.py` imports `DEFAULT_ROLES` and `code_review_topology` from the package at its top (line 13), and both are defined in `code_review/__init__.py`, so an import at the top of `__init__.py` closes a cycle, and one below the definitions breaks `E402`. Card 186 leaves `RECORD` at its module path, where every caller imports it today. The form ("Package faces") names it as the exception: a face leaves out a name whose module imports the face.

## Settled, with grounds

- **`httpx` in `models/ollama/connection.py`.** The three imports stay inside `post_chat`, `stream_chat` and `show_model` (lines 68, 94, 123). `pyproject.toml` declares `httpx` only in the `dev` and `openai-compat` extras, so the package must load without it (rule 9's exception; form, "Tooling, as installed"), and `ruff-form.toml` ignores `PLC0415` for this one file. `tests/agents/models/test_ollama_context_tokens.py` relies on it too: it replaces `sys.modules["httpx"]` after the module is loaded. Card 192 finishes the file.
- **What a face states.** A face names at least every name that code outside the package imports, tests aside, the types those names take or return, and the package's own errors (form, "Package faces"). Every import of these packages in `src`, `research`, `scripts` and substrate-ui was compared with the faces. `topologies/coding_flow/` lacked six names, which card 187 adds: `CodingTask`, `GateResult`, `kvstore_task`, `parse_artifacts`, `run_gate`, `sanitize_candidate_artifacts`. The other faces lack only `model_step`, `tool_runner` and the two names of `ci_configuration.py`, below. Beyond that minimum, a module's public names are its `__all__` where it has one, otherwise the names it defines without a leading underscore (PEP 8, "Public and Internal Interfaces"). A subpackage states its own names. `topologies/` holds no module of its own, so its face states the four topology constructors.
- **`pytest` in `runtime_faults.py`.** The `testing_support` face imports this module, and the shipped example `examples/tool_loop/calculator.py` imports from that package. `pytest` is only in the `dev` extra and is used only in annotations, so card 183 imports it under `TYPE_CHECKING`.
- **`gate.py` lines 104–106.** The form's `PLC0415` list names these three standard-library imports; card 187 moves them to the module top.
- **Names a face leaves out.** A face leaves out a name one of its own modules bears (rule 5; form, "Package faces"). In this group that is `model_step` and `tool_runner` in `topologies/tool_loop/` (card 190). The `__all__` of every other face in the group was compared with its package's module names, and none matches.
- **`ci_configuration` stays out of the `code_review` face.** The function bears its module's name (rule 5), and a test imports the submodule by that name.
- **The `NOTE` in `models/__init__.py` stays.** Card 178 answers its first question; the package's new name comes in pass 5 (plan, comment 20).
- **Docstrings kept.** `coding_flow/__init__.py`, `tool_loop/topology.py` and `tool_loop/tool_runner.py` open with one sentence and cite no history.

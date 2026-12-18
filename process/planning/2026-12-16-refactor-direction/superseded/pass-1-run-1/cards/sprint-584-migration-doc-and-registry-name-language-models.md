# Sprint 584 — the migration page and the canonical home registry name the language_models homes

```yaml
---
id: 584
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Models deck row +48. Written against substrate `fbddbee4` as cards 369–391 leave the package and as card 467 leaves `process/WORKING_AGREEMENT.md`. Card 467 replaces registry line 141 with two lines, so every line of that file after 141 sits one lower than at `fbddbee4`; the numbers below are the ones after 467, with the `fbddbee4` number in brackets. No card at or after 229 changes `docs/architecture/public-api-migration.md`.

## scope

Make `docs/architecture/public-api-migration.md` (lines 16 and 36) and the canonical home registry of `process/WORKING_AGREEMENT.md` name the model adapters' homes in `substrate/language_models/`: the eleven registry rows for the adapter modules, the two daily-driver rows that cite `rate_limit.py` and `ollama/introspection.py`, the tokenizers bridge line and the B2 boundary row. Chunk 1 left these rows to this chunk (deck chunk 1, "Chunk 1d corrections", 3, on card 131). Each row names its exception in the package's exceptions module, in the form row 63 uses (`RegistrationError` in `substrate/topology/exceptions.py`). The property to check: neither file names `substrate/agents/` for a model-adapter module, `substrate.models` or `language/token_count.py`, and each changed row names a path that exists under `src/substrate/language_models/`.

## prerequisites

- 467 (changes `process/WORKING_AGREEMENT.md`; this card's line numbers follow it)
- 369, 373 (the two exceptions modules), 375–387 (the modules at their new paths), 391

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/architecture/public-api-migration.md` (82 lines)
- `process/WORKING_AGREEMENT.md` (414 lines, as card 467 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- In `process/WORKING_AGREEMENT.md` only the fifteen lines named change, and in each only the span quoted; the file keeps 414 lines.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/public-api-migration.md`
- `process/WORKING_AGREEMENT.md`

### Steps

1. In `docs/architecture/public-api-migration.md`, replace line 16.

   Old:

```markdown
Model adapters live under `substrate.models`, tools under `substrate.tools`, and reusable
```

   New:

```markdown
Model adapters live under `substrate.language_models`, tools under `substrate.tools`, and reusable
```

2. In the same file, replace line 36.

   Old:

```markdown
| `agents` model responders | `models/` |
```

   New:

```markdown
| `agents` model responders, then `models/` | `language_models/` |
```

3. In `process/WORKING_AGREEMENT.md`, in each line below, replace the old span with the new span. Every other character of the line stays. Each old span occurs once in its line.

   | Line | Old span | New span |
   |---|---|---|
   | 134 | `` `substrate/agents/model_call.py` `` | `` `substrate/language_models/model_call.py`; `ProviderStatusError` in `substrate/language_models/exceptions.py` `` |
   | 135 | `` `substrate/agents/token_count.py`, `substrate/agents/tokenizers/` `` | `` `substrate/language_models/token_count.py`, `substrate/language_models/tokenizers/` `` |
   | 155 [154] | `` `substrate/agents/model_capabilities.py` `` | `` `substrate/language_models/model_capabilities.py`; `IntrospectionUnavailable` and `ContextLengthUnknown` in `substrate/language_models/exceptions.py` `` |
   | 156 [155] | `` `substrate/agents/deterministic_responder.py` `` | `` `substrate/language_models/deterministic_responder.py` `` |
   | 157 [156] | `` `substrate/agents/ensemble_responder.py` `` | `` `substrate/language_models/ensemble_responder.py` `` |
   | 158 [157] | `` `substrate/agents/rate_limit.py` `` | `` `substrate/language_models/rate_limit.py`; `ProviderRateLimited` in `substrate/language_models/exceptions.py` `` |
   | 159 [158] | `` `substrate/agents/ollama/connection.py` `` | `` `substrate/language_models/ollama/connection.py` `` |
   | 160 [159] | `` `substrate/agents/ollama/responder.py` `` | `` `substrate/language_models/ollama/responder.py` `` |
   | 161 [160] | `` `substrate/agents/ollama/introspection.py` `` | `` `substrate/language_models/ollama/introspection.py` `` |
   | 162 [161] | `` `substrate/agents/command_line/responder.py` `` | `` `substrate/language_models/command_line/responder.py` `` |
   | 163 [162] | `` `substrate/agents/command_line/stream_parsers.py` `` | `` `substrate/language_models/command_line/stream_parsers.py`; `HarnessStreamError` in `substrate/language_models/command_line/exceptions.py` `` |
   | 206 [205] | `` `substrate/src/substrate/agents/rate_limit.py` `` | `` `substrate/src/substrate/language_models/rate_limit.py` `` |
   | 208 [207] | `` `substrate/src/substrate/agents/ollama/introspection.py` (the `/api/show` reads), `substrate/src/substrate/agents/model_capabilities.py` (the errors) `` | `` `substrate/src/substrate/language_models/ollama/introspection.py` (the `/api/show` reads), `substrate/src/substrate/language_models/exceptions.py` (the errors) `` |
   | 249 [248] | `` (`language/token_count.py`, `` and, later in the line, `` (`language/tokenizers/claude-tokenizer.json`, `` | `` (`language_models/token_count.py`, `` and `` (`language_models/tokenizers/claude-tokenizer.json`, `` |
   | 264 [263] | `` `RateLimitedResponder` shim at `agents/rate_limit.py` `` | `` `RateLimitedResponder` shim at `language_models/rate_limit.py` `` |

### Content assertions

- `sh -c "! grep -q 'substrate\.models' docs/architecture/public-api-migration.md"` returns 0.
- `grep -c 'language_models' docs/architecture/public-api-migration.md` prints `2`.
- `sh -c "! grep -qE 'agents/(model_call|token_count|tokenizers|model_capabilities|deterministic_responder|ensemble_responder|rate_limit|ollama/|command_line/)|\(\`language/(token_count|tokenizers)' process/WORKING_AGREEMENT.md"` returns 0.
- `grep -c 'language_models/' process/WORKING_AGREEMENT.md` prints `15`.
- `wc -l < process/WORKING_AGREEMENT.md` prints `414`.
- `sh -c 'for p in model_call.py exceptions.py token_count.py tokenizers model_capabilities.py deterministic_responder.py ensemble_responder.py rate_limit.py ollama/connection.py ollama/responder.py ollama/introspection.py command_line/responder.py command_line/stream_parsers.py command_line/exceptions.py; do test -e src/substrate/language_models/$p || exit 1; done'` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `git diff --stat -- process/WORKING_AGREEMENT.md docs/architecture/public-api-migration.md`

No `ruff`, `mypy` or test command: the card changes no Python file and no test reads either document.

## observation contract

- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The migration page and every registry row for a model-adapter home name `substrate/language_models/`, and every assertion above holds.

## notes

- Inventory I-7 and M1; deck row +48.
- `grep -c` counts lines: the fifteen changed lines each hold `language_models/` at least once, and no other line of the file does.
- Registry rows that name `substrate/agents/` for other homes (tools, tool loop, patterns, testing) belong to the chunks that move those homes and are not changed here.
- `process/BLACKBOARD.md` is not written.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

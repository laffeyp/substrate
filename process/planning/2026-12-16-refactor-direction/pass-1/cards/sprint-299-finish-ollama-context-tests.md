---
id: 299
status: pending
phase: 1
pass_kind: docs
---

# Sprint 299 — finish the Ollama context-length tests

## scope

Finish `tests/agents/models/test_ollama_context_tokens.py` and `tests/agents/models/test_ollama_context_truncation_real_model.py`: the docstring of each becomes one plain sentence that says what the module tests, and the first imports `ContextLengthUnknown` from `substrate.models.exceptions`, its home in the form. No other line changes.

## prerequisites

- 171 (creates `src/substrate/models/exceptions.py`)
- 172 (`model_capabilities.py` takes `ContextLengthUnknown` from that module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/exceptions.py`
- `tests/agents/models/test_ollama_context_tokens.py`
- `tests/agents/models/test_ollama_context_truncation_real_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, marker or assertion changes.
- The `monkeypatch.setitem` of `httpx` in `sys.modules` stays.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ollama_context_tokens.py`
- `tests/agents/models/test_ollama_context_truncation_real_model.py`

### Edits

**`tests/agents/models/test_ollama_context_tokens.py`**, lines 3–12. Old:

```
"""Sprint 208 — Ollama /api/show driver context lookup + 60-s TTL cache.

Live daemon lookup happens through `OllamaResponder.context_tokens()`, verified
against the /api/show contract in `WORKING_AGREEMENT.md` §"Ollama /api/show".
Every model family carries its own `<family>.context_length` key —
`llama.context_length`, `qwen2.context_length`, `deepseek4.context_length`
(the last verified live 2026-08-25 = 1_048_576). The reader iterates
`model_info` and takes the first key ending in `.context_length`, so a new
family (say `gemma3.context_length`) requires no code change.
"""
```

New:

```
"""Tests that OllamaResponder.context_tokens reads the context length of any model family."""
```

**`tests/agents/models/test_ollama_context_tokens.py`**, line 20 before the edit above. Old:

```
from substrate.models.model_capabilities import ContextLengthUnknown
```

New:

```
from substrate.models.exceptions import ContextLengthUnknown
```

**`tests/agents/models/test_ollama_context_truncation_real_model.py`**, lines 3–25. Old:

```
"""Sprint 051 — Ollama silently truncates a prompt larger than num_ctx.

Regression pin for the mismatch surfaced by the sprint 050 audit: our
compaction budgeted against the model's advertised context length
(`resolve_driver_context_tokens` reads `/api/show`), but the responder
capped Ollama input via `num_ctx` — a hardcoded 32768 before
the fix. When the two disagreed, Ollama dropped the front of the prompt
silently. No error, no warning. Only `prompt_eval_count` on the response
tells you.

This test pins the behaviour:

1. Send a ~2000-token prompt with num_ctx=512 to llama3.2:1b. Assert
   `prompt_eval_count < 512` and confirm the RESPONSE is coherent for
   the TAIL of the prompt only — a lower cap means the head silently
   disappeared. This is a live behavioural test of Ollama itself.

2. Same prompt with num_ctx=4096 (comfortably above the prompt). Assert
   `prompt_eval_count >= 400` — Ollama read most of the prompt this time.
   Match compaction budget to num_ctx and truncation stops.

Gate: @pytest.mark.realmodel. Skipped when Ollama or llama3.2:1b is absent.
"""
```

New:

```
"""Tests against a live Ollama that a prompt longer than num_ctx is cut without an error."""
```

### Content assertions

- `grep -qxF 'from substrate.models.exceptions import ContextLengthUnknown' tests/agents/models/test_ollama_context_tokens.py`
- `sh -c '! grep -q "model_capabilities" tests/agents/models/test_ollama_context_tokens.py'`
- `grep -qxF '"""Tests that OllamaResponder.context_tokens reads the context length of any model family."""' tests/agents/models/test_ollama_context_tokens.py`
- `grep -qxF '"""Tests against a live Ollama that a prompt longer than num_ctx is cut without an error."""' tests/agents/models/test_ollama_context_truncation_real_model.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. The two tests of `test_ollama_context_truncation_real_model.py` skip themselves when Ollama or `llama3.2:1b` is absent (lines 42–48); a skip still exits 0. Between cards 171 and 172, `model_capabilities.py` still defines its own `ContextLengthUnknown`, which `ollama/introspection.py` raises, so this card waits for 172.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

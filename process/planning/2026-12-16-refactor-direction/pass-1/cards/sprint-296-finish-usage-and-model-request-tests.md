---
id: 296
status: pending
phase: 1
pass_kind: docs
---

# Sprint 296 — finish the usage and model-request tests

## scope

Finish `tests/agents/models/test_metering.py` and `tests/agents/models/test_model_request.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_metering.py`
- `tests/agents/models/test_model_request.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_metering.py`
- `tests/agents/models/test_model_request.py`

### Edits

**`tests/agents/models/test_metering.py`**, lines 3–18. Old:

```
"""ModelUsage at the Responder seam — Sprint 1 of the objective-validation layer.

The matched-compute comparison the benchmarking layer rests on needs per-model-call token/latency
data, and the seam used to discard it (`OllamaResponder._content` kept only `message.content`).
These tests cover the seam in three regimes, all WITHOUT a network:

  - the deterministic stand-in derives stable usage (so a CI record stays byte-identical), verified
    end-to-end by emitting a ModelUsage event from a Producer and reading it back off the record;
  - the Ollama accounting parser reads prompt_eval_count / eval_count / total_duration off a literal
    /api/chat response dict (no daemon needed — the parse is a pure static method);
  - two runs of the metered topology are byte-identical (the derived usage did not break
    determinism).

The real-provider path (OllamaResponder.respond against a live daemon) is exercised in the
gated @realmodel walkthroughs, not here — the same dual-mode boundary every topology uses.
"""
```

New:

```
"""Tests the usage the deterministic and Ollama responders report, and that a run records it."""
```

**`tests/agents/models/test_model_request.py`**, lines 3–16. Old:

```
"""Sprint 395 — the byte-identity guard for the stage-6 model seam (Branch by Abstraction).

Card 395 adds `ModelRequest`, `ModelResponse` and `respond` BESIDE the old model-call path; it
removes no branch and no call site. The hard behavior guard is byte-identity: a
`DeterministicResponder.respond(ModelRequest(prompt, system))` must return a `ModelResponse` whose
`text` and `usage` are byte-identical to `call_responder_metered(responder, prompt, system=system)`
for the SAME seeded responder, so the abstraction can later replace the old path without changing
one byte of a CI record. The two cases that matter are empty `system` (folds to the bare prompt) and
non-empty `system` (DeterministicResponder has no system channel, so `joined_prompt` prefixes it).

`ModelUsage` is a frozen msgspec Struct, so `==` IS field-wise byte equality (model, prompt_tokens,
completion_tokens, wall_ms, estimated). The test asserts each field explicitly as well, so a failure
names which field diverged rather than printing two Struct reprs.
"""
```

New:

```
"""Tests that DeterministicResponder.respond matches call_responder_metered byte for byte."""
```

### Content assertions

- `grep -qxF '"""Tests the usage the deterministic and Ollama responders report, and that a run records it."""' tests/agents/models/test_metering.py`
- `grep -qxF '"""Tests that DeterministicResponder.respond matches call_responder_metered byte for byte."""' tests/agents/models/test_model_request.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_metering.py tests/agents/models/test_model_request.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_metering.py tests/agents/models/test_model_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_metering.py tests/agents/models/test_model_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_metering.py tests/agents/models/test_model_request.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_metering.py tests/agents/models/test_model_request.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

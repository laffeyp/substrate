# Sprint 184 — `test_model_request.py` and `test_ollama_context_tokens.py` open with one plain sentence

```yaml
---
id: 184
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/models/test_model_request.py` (lines 3–16, citing sprint 395 and stage 6) and of `tests/agents/models/test_ollama_context_tokens.py` (lines 3–12, citing sprint 208 and a § mark) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_model_request.py` (59 lines)
- `tests/agents/models/test_ollama_context_tokens.py` (102 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_model_request.py`
- `tests/agents/models/test_ollama_context_tokens.py`

### Steps

1. In `tests/agents/models/test_model_request.py`, replace lines 3–16 with one line. Line 17 (blank) and line 18 (`from __future__ import annotations`) stay.

   Old (lines 3–16):

```python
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

   New (line 3):

```python
"""Tests that DeterministicResponder.respond matches call_responder_metered byte for byte."""
```

2. In `tests/agents/models/test_ollama_context_tokens.py`, replace lines 3–12 with one line. Line 13 (blank) and line 14 (`from __future__ import annotations`) stay.

   Old (lines 3–12):

```python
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

   New (line 3):

```python
"""Tests that OllamaResponder.context_tokens reads any model family's context length."""
```

### Content assertions

- `grep -cF '"""Tests that DeterministicResponder.respond matches call_responder_metered byte for byte."""' tests/agents/models/test_model_request.py` prints `1`.
- `grep -cF '"""Tests that OllamaResponder.context_tokens reads any model family'"'"'s context length."""' tests/agents/models/test_ollama_context_tokens.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_model_request.py tests/agents/models/test_ollama_context_tokens.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_model_request.py tests/agents/models/test_ollama_context_tokens.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_model_request.py tests/agents/models/test_ollama_context_tokens.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 61 and 62 ("Review corrections", "Gap B, every file").
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- The old text of `test_ollama_context_tokens.py` names a 60-second cache that no test in the file checks; the new sentence says only what the five tests check.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 185 — `test_ollama_context_truncation_real_model.py` and `test_ollama_stream.py` open with one plain sentence

```yaml
---
id: 185
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/models/test_ollama_context_truncation_real_model.py` (lines 3–25, citing sprints 050 and 051) and of `tests/agents/models/test_ollama_stream.py` (lines 3–9, citing sprint 554a and 554b) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ollama_context_truncation_real_model.py` (110 lines)
- `tests/agents/models/test_ollama_stream.py` (37 lines)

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

- `tests/agents/models/test_ollama_context_truncation_real_model.py`
- `tests/agents/models/test_ollama_stream.py`

### Steps

1. In `tests/agents/models/test_ollama_context_truncation_real_model.py`, replace lines 3–25 with one line. Line 26 (blank) and line 27 (`from __future__ import annotations`) stay.

   Old (lines 3–25):

```python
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

   New (line 3):

```python
"""Tests against a live Ollama that a prompt longer than num_ctx is cut without an error."""
```

2. In `tests/agents/models/test_ollama_stream.py`, replace lines 3–9 with one line. Line 10 (blank) and line 11 (`from __future__ import annotations`) stay.

   Old (lines 3–9):

```python
"""The pure members of OllamaResponder's streaming read (sprint 554a).

`thinking` and `streamed_reply` are the no-I/O halves of the 554a streaming
addition: the public read of the `think` flag, and the assembly of a streamed
reply's accumulated `content` with its final NDJSON line. The network path —
`astream_chat` against a live daemon — is covered by the session test in 554b.
"""
```

   New (line 3):

```python
"""Tests OllamaResponder.thinking and streamed_reply, the parts of its stream with no I/O."""
```

### Content assertions

- `grep -cF '"""Tests against a live Ollama that a prompt longer than num_ctx is cut without an error."""' tests/agents/models/test_ollama_context_truncation_real_model.py` prints `1`.
- `grep -cF '"""Tests OllamaResponder.thinking and streamed_reply, the parts of its stream with no I/O."""' tests/agents/models/test_ollama_stream.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_context_truncation_real_model.py tests/agents/models/test_ollama_stream.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_context_truncation_real_model.py tests/agents/models/test_ollama_stream.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_context_truncation_real_model.py tests/agents/models/test_ollama_stream.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 63 and 64.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- The two tests of `test_ollama_context_truncation_real_model.py` carry `pytest.mark.realmodel` and skip when Ollama or `llama3.2:1b` is absent; pytest still returns 0.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 663 — `test_metadata_probes.py` and `test_ollama_connection.py` open with one plain sentence

```yaml
---
id: 663
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 504 leaves `tests/agents/models/test_metadata_probes.py` and card 503 leaves `tests/agents/models/test_ollama_connection.py`. 504 replaces lines 19–22 (four import lines) with four lines; 503 replaces lines 14–18 with five lines and changes line 46 in place. Neither changes lines 1–17 of `test_metadata_probes.py`, lines 1–13 of `test_ollama_connection.py`, or either line count (52 and 306).

## scope

Replace the module docstrings of `tests/agents/models/test_metadata_probes.py` (lines 3–15, which cite "Card 402" and "the card-400 finding") and `tests/agents/models/test_ollama_connection.py` (lines 3–4, which cite "card A12") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, names no card, and both test files pass.

## prerequisites

- 504 (`test_metadata_probes.py` as it leaves it)
- 503 (`test_ollama_connection.py` as it leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_metadata_probes.py` (52 lines, after card 504)
- `tests/agents/models/test_ollama_connection.py` (306 lines, after card 503)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; the import lines stay as cards 504 and 503 leave them, and no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_metadata_probes.py`
- `tests/agents/models/test_ollama_connection.py`

### Steps

1. In `tests/agents/models/test_metadata_probes.py`, replace lines 3–15 (thirteen lines, from `"""Card 402 — the driver-metadata capability Protocols are faithful to the real adapters.` to the closing `"""`) with this line:

```python
"""Tests that the metadata capability protocols match the Ollama and command-line Responders."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 40 lines.

2. In `tests/agents/models/test_ollama_connection.py`, replace lines 3–4.

   Old:

```python
"""One Ollama connection (card A12): the retry policy `post_chat` and `stream_chat` share, the
typed 429/503 failure, and the single `/api/show` read, against an in-process httpx transport."""
```

   New:

```python
"""Tests the Ollama connection: its retries, its 429 and 503 errors, and its model show request."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 305 lines.

### Content assertions

- `sed -n 3p tests/agents/models/test_metadata_probes.py` prints `"""Tests that the metadata capability protocols match the Ollama and command-line Responders."""`.
- `sed -n 3p tests/agents/models/test_ollama_connection.py` prints `"""Tests the Ollama connection: its retries, its 429 and 503 errors, and its model show request."""`.
- `test -z "$(sed -n 4p tests/agents/models/test_metadata_probes.py)" && test -z "$(sed -n 4p tests/agents/models/test_ollama_connection.py)"` returns 0.
- `test "$(wc -l < tests/agents/models/test_metadata_probes.py | tr -d ' ')" = 40 && test "$(wc -l < tests/agents/models/test_ollama_connection.py | tr -d ' ')" = 305` returns 0.
- `sh -c "! grep -niE 'card [0-9A]' tests/agents/models/test_metadata_probes.py tests/agents/models/test_ollama_connection.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_metadata_probes.py tests/agents/models/test_ollama_connection.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_metadata_probes.py tests/agents/models/test_ollama_connection.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_metadata_probes.py tests/agents/models/test_ollama_connection.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after cards 503 and 504.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-3 and B-4 (docstrings that cite card ids; deck Settled G2). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

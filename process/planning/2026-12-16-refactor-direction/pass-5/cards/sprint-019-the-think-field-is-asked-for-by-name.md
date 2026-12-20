---
id: 019
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 019 — the think field is asked for by name

## scope

`ollama_think_field`, in `src/substrate_language_models/ollama/responder.py`, takes `think` by its name, and its test calls it so.

## prerequisites

- 014 (moves both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_language_models/ollama/responder.py`
- `tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The request holds the same `think` for each effort and each flag.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_language_models/ollama/responder.py`
- `tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py`

### Edits

Line numbers are those of the files at `de6c351f`, under their old folders.

**`src/substrate_language_models/ollama/responder.py`**, line 23. Old:

```python
def ollama_think_field(reasoning_effort: str | None, think: bool) -> bool | str:
```

New:

```python
def ollama_think_field(reasoning_effort: str | None, *, think: bool) -> bool | str:
```

**`src/substrate_language_models/ollama/responder.py`**, line 100. Old:

```python
        think = ollama_think_field(self._reasoning_effort, self._think)
```

New:

```python
        think = ollama_think_field(self._reasoning_effort, think=self._think)
```

**`tests/…/test_ollama_reasoning_effort.py`**, lines 5–10, as card 014 leaves them. Old:

```python
from __future__ import annotations

import pytest

from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.ollama.responder import ollama_think_field
```

New:

```python
import pytest

from substrate_language_models.ollama.responder import OllamaResponder, ollama_think_field
```

**`tests/…/test_ollama_reasoning_effort.py`**, lines 28–30. Old:

```python
def test_think_field_mapping(effort: str | None, think: bool, expected: bool | str) -> None:
    assert ollama_think_field(effort, think) == expected
    assert type(ollama_think_field(effort, think)) is type(expected)
```

New:

```python
def test_an_effort_wins_over_the_think_flag(effort, think, expected):
    assert ollama_think_field(effort, think=think) == expected
```

**`tests/…/test_ollama_reasoning_effort.py`**, lines 43–44. Old:

```python
@pytest.mark.parametrize("think", [False, True])
def test_request_without_effort_sends_the_think_bool(think: bool) -> None:
```

New:

```python
@pytest.mark.parametrize("think", [False, True])
def test_request_without_effort_sends_the_think_bool(think):
```

### Content assertions

- `grep -q "self._reasoning_effort, think=self._think)" src/substrate_language_models/ollama/responder.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/ollama/responder.py tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415 src/substrate_language_models/ollama/responder.py tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/ollama/responder.py tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_language_models/ollama/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/ollama/test_ollama_reasoning_effort.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: a boolean is passed by its name.
- 21: the test is named for the behavior.

## done criteria

`FBT001` finds nothing in either file.

## notes

The second assertion of the first test, on the type, goes with nothing lost: every expected value is `True`, `False` or a word, and none of the words equals a boolean. Nothing outside the module and this test calls the function in either repository.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 238
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 238 — substrate-ui's context window catches the renamed model errors

## scope

In `../substrate-ui`, `topologies/session/model_drivers/context_window.py` catches `ContextLengthUnknownError` and `IntrospectionUnavailableError`, imported from `substrate.models.exceptions`, and `tests/orchestration/drivers/test_context_tokens_cache.py` catches the second.

## prerequisites

- 201, 202 (add and raise the two names)
- 249 (installs the substrate of this pass in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 237. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/models/exceptions.py`
- `topologies/session/model_drivers/context_window.py`
- `tests/orchestration/drivers/test_context_tokens_cache.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A server that does not answer, and a model without a context length, still give the command-line answer.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/topologies/session/model_drivers/context_window.py`
- `../substrate-ui/tests/orchestration/drivers/test_context_tokens_cache.py`

### Edits

**`../substrate-ui/topologies/session/model_drivers/context_window.py`**, lines 31–38. Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.models.model_capabilities import (
    CommandMetadata,
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ModelIntrospection,
)
```

New:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.exceptions import ContextLengthUnknownError, IntrospectionUnavailableError
from substrate.models.model_call import Responder
from substrate.models.model_capabilities import CommandMetadata, ModelIntrospection
```

**`../substrate-ui/topologies/session/model_drivers/context_window.py`**, line 201. Old:

```python
        except (ContextLengthUnknown, IntrospectionUnavailable):
```

New:

```python
        except (ContextLengthUnknownError, IntrospectionUnavailableError):
```

**`../substrate-ui/tests/orchestration/drivers/test_context_tokens_cache.py`**, line 20. Old:

```python
from substrate.models.model_capabilities import IntrospectionUnavailable
```

New:

```python
from substrate.models.exceptions import IntrospectionUnavailableError
```

**`../substrate-ui/tests/orchestration/drivers/test_context_tokens_cache.py`**, line 99. Old:

```python
    with pytest.raises(IntrospectionUnavailable):
```

New:

```python
    with pytest.raises(IntrospectionUnavailableError):
```

### Content assertions

- `sh -c '! git grep -nwE "ContextLengthUnknown|IntrospectionUnavailable" -- topologies daemon launch command_line scripts tests'`

### Command exit codes

- `uv run --project . ruff check topologies/session/model_drivers/context_window.py tests/orchestration/drivers/test_context_tokens_cache.py` returns 0
- `uv run --project . ruff format --check topologies/session/model_drivers/context_window.py tests/orchestration/drivers/test_context_tokens_cache.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/drivers/test_context_tokens_cache.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add topologies/session/model_drivers/context_window.py tests/orchestration/drivers/test_context_tokens_cache.py
git commit -m "pass 3, card 238: the context window catches the renamed model errors"
```

## observation contract

None; the card changes no behavior.

## rules

- 11: each name is imported from the module that defines it.
- 17: substrate-ui uses the names the library raises.

## done criteria

No Python file of substrate-ui names the two old names.

## notes

`substrate/models/model_capabilities.py` gave the two old names to these two importers, and still gives them to any other until pass 6, so no card changes it.

`lint-imports` runs because `topologies/` now imports a module of substrate it did not import before. The contract "session and product topologies import no … substrate internals" forbids `substrate.exceptions`, not `substrate.models.exceptions`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

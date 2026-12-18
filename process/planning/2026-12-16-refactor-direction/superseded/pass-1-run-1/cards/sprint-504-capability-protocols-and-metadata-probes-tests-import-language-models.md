# Sprint 504 — the capability-protocol and metadata-probe tests import language_models

```yaml
---
id: 504
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck card 395. Written against substrate `fbddbee4` as cards 369–391 leave it; no card changes either file before this one.

## scope

Change the `substrate.models` imports of `tests/agents/models/test_capability_protocols.py` and `tests/agents/models/test_metadata_probes.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 376, 377, 385, 387)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_capability_protocols.py` (73 lines)
- `tests/agents/models/test_metadata_probes.py` (52 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only import lines change; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_capability_protocols.py`
- `tests/agents/models/test_metadata_probes.py`

### Steps

1. In `tests/agents/models/test_capability_protocols.py`, replace lines 20–22 and line 27. Lines 23–26 (the three names and the closing parenthesis) stay.

   Old (lines 20–22):

```python
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_capabilities import (
```

   New:

```python
from substrate.language_models.command_line.responder import CommandLineResponder
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_capabilities import (
```

   Old (line 27):

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

2. In `tests/agents/models/test_metadata_probes.py`, replace lines 19–22.

   Old:

```python
from substrate.models.command_line.responder import CommandLineResponder
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_capabilities import CommandMetadata, ModelIntrospection
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.command_line.responder import CommandLineResponder
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_capabilities import CommandMetadata, ModelIntrospection
from substrate.language_models.ollama.responder import OllamaResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py"` returns 0.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_capability_protocols.py` prints `4`.
- `grep -c '^from substrate\.language_models\.' tests/agents/models/test_metadata_probes.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `10 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- The protocols are `runtime_checkable`; the classes are the same objects at both paths (cards 376, 377, 385, 387), so every `isinstance` result is unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

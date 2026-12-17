# Sprint 140 — `ProducerKind` moves from `names.py` into `producer.py`

```yaml
---
id: 140
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `0aaa53d0`, whose `src/` is that of `2f3fb7fc`, as cards 004 and 139 leave `src/substrate/names.py` and cards 007, 013, 018, 051 and 126 leave `src/substrate/producer.py`.

## scope

Move the NewType `ProducerKind` from `src/substrate/names.py` into `src/substrate/producer.py`, the module of the part it names: `Producer.kind` returns a `ProducerKind`, and no other module uses it. The property to check: `substrate.producer` defines `ProducerKind`, `substrate.names` does not, and `Producer.kind` derives the same kinds.

## prerequisites

- 126 (`producer.py` exists, with the import lines quoted below)
- 139 (`names.py` is the 22-line file it leaves)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/names.py` (22 lines)
- `src/substrate/producer.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.producer.__all__` stays `["Producer", "Body", "ContextBody", "on_failure"]`; `ProducerKind` is a module name, not added to it.
- NOTE 14 (three comment lines above `def on_failure(`) is not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/names.py`
- `src/substrate/producer.py`

### Steps

1. In `src/substrate/names.py`, delete line 8:

```python
ProducerKind = _NewType("ProducerKind", str)
```

   The file is then 21 lines.
2. In `src/substrate/producer.py`, change two import lines.

   Old:

```python
from typing import Any, Protocol, TYPE_CHECKING, runtime_checkable
```

   New:

```python
from typing import Any, NewType, Protocol, TYPE_CHECKING, runtime_checkable
```

   Old:

```python
from .names import ProducerKind, kebab
```

   New:

```python
from .names import kebab
```

3. In the same file, directly above the line `class Body[In, Out](Protocol):`, put this line, followed by two blank lines:

```python
ProducerKind = NewType("ProducerKind", str)
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/names.py src/substrate/producer.py`.

### Content assertions

- `sh -c "! grep -q 'ProducerKind' src/substrate/names.py"` returns 0.
- `test "$(wc -l < src/substrate/names.py)" -eq 21` returns 0.
- `grep -c '^ProducerKind = NewType("ProducerKind", str)$' src/substrate/producer.py` prints `1`.
- `grep -c '^from .names import kebab$' src/substrate/producer.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.names as n, substrate.producer as p; assert not hasattr(n, 'ProducerKind') and p.ProducerKind('x') == 'x'; assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/names.py src/substrate/producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/names.py src/substrate/producer.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/names.py src/substrate/producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_on_failure.py tests/kernel/test_typed_topology.py tests/kernel/test_to_registration.py tests/test_public_api.py -q`

## observation contract

- No record changes by design: every Producer kind is derived by the same code. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`producer.py` defines `ProducerKind`, `names.py` does not, and every command above returns 0.

## notes

- Gap C of the review. `git grep -nw ProducerKind -- '*.py'` at `0aaa53d0` finds it in `src/substrate/producer/definition.py` (lines 13, 41, 49) and in `names.py`, nowhere else but a docstring of `runtime/lifecycle_events.py`, which card 035 replaces. After cards 018, 051 and 126 the use is `producer.py`'s.
- The typing line is the one card 007 writes into `producer/definition.py` and card 051 carries into the package; neither 013 nor 126 changes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

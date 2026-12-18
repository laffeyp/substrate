# Sprint 520 — the topology-replay and typed-topology tests import language_models

```yaml
---
id: 520
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +13. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 092, 121 and 217, merged at `fbddbee4`, changed `tests/kernel/test_typed_topology.py` earlier; the line below is as they left it. No card changes `test_topology_replay.py`.

## scope

Change the `substrate.models` import of `tests/examples/test_topology_replay.py` and of `tests/kernel/test_typed_topology.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_topology_replay.py` (61 lines)
- `tests/kernel/test_typed_topology.py` (276 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_topology_replay.py`
- `tests/kernel/test_typed_topology.py`

### Steps

1. In `tests/examples/test_topology_replay.py`, replace line 15, and in `tests/kernel/test_typed_topology.py`, replace line 26. Both lines read the same.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. `uv run --locked --extra dev --python 3.12 ruff format tests/examples/test_topology_replay.py tests/kernel/test_typed_topology.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/examples/test_topology_replay.py tests/kernel/test_typed_topology.py"` returns 0.
- `sed -n 15p tests/examples/test_topology_replay.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 26p tests/kernel/test_typed_topology.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_topology_replay.py tests/kernel/test_typed_topology.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_topology_replay.py tests/kernel/test_typed_topology.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_topology_replay.py tests/kernel/test_typed_topology.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only. (`test_typed_topology.py` runs `mypy --strict` on `tests/kernel/typed_topology_negatives.py` itself; that file is not changed.)

## observation contract

- The pytest command reports `14 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). `tests/support/typed_ensemble.py`, which `test_typed_topology.py` imports, is retargeted in card 522.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

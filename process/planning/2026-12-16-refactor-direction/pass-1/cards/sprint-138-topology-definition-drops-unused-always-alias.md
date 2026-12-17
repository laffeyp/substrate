# Sprint 138 — `topology/definition.py` stops importing `always` under a private alias

```yaml
---
id: 138
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `0aaa53d0`, whose `src/` is that of `2f3fb7fc`, as cards 021, 040 and 111 leave `src/substrate/topology/definition.py`.

## scope

Remove the one import line of `src/substrate/topology/definition.py` that binds `always` from `substrate.names` as `_always_pred`. Nothing reads `_always_pred`; the line exists only to keep the name reachable. The property to check: the file no longer names `always`, and nothing in the tree reads `_always_pred`.

## prerequisites

- 021 (the line reads `from ..names import always as _always_pred  # noqa: F401  (re-export stability)`)
- Deck order: this card runs after 137 and before 139, which moves `always` out of `substrate.names`.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/definition.py` (268 lines at `0aaa53d0`; cards 021, 040 and 111 change its header and import lines only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only the one line below goes. Every other import, NOTE 3 and NOTE 4 (above `class Topology` and `class Fragment`), and every function are not touched.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`

### Steps

1. In `src/substrate/topology/definition.py`, delete this line, which stands between the import of `Subscription as _Subscription` from `..event` and the import of `Body as _Body, Producer as _Producer`:

```python
from ..names import always as _always_pred  # noqa: F401  (re-export stability)
```

   The file is one line shorter. No other line changes.

### Content assertions

- `sh -c "! grep -qw 'always' src/substrate/topology/definition.py"` returns 0.
- `sh -c "! git grep -n '_always_pred' -- src tests research scripts"` returns 0.
- `grep -c '^# NOTE:' src/substrate/topology/definition.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topology.definition as d; assert not hasattr(d, '_always_pred') and d.Topology"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/definition.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_to_registration.py tests/library/test_composition.py tests/test_public_api.py -q`

## observation contract

- No record changes by design: a Trigger's default `when` is `always` as `trigger.py` binds it, which this card does not touch. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`topology/definition.py` no longer imports `always`, nothing reads `_always_pred`, and every command above returns 0.

## notes

- Gap C of the review: `always` belongs to the Trigger (it is the default of `Trigger.when`), and card 139 moves it into `trigger.py`. This line would otherwise keep `substrate.names` as its source.
- `git grep -n '_always_pred'` at `0aaa53d0` prints only `src/substrate/topology/definition.py:33`; no file of substrate-ui names it. The name is private (PEP 8, leading underscore), so dropping it changes no public surface; `substrate.topology.definition` is not in any `__all__` that lists it.
- `# noqa: F401` goes with the line; the other `# noqa` comments of the file stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

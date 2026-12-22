---
id: 012
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 012 — `topology` package face drops `Fragment` and `TopologyBuilder`

## scope

`topology/__init__.py` lists only the pass-6 public names of the topology area.

## prerequisites

- 011

`Fragment` and `TopologyBuilder` still exist in their modules. This card only stops re-exporting them from `topology/__init__.py`.

## context_files

- `src/substrate/topology/__init__.py` as card 011 leaves `substrate/__init__.py`

## artifact contract

### Files modified

- `src/substrate/topology/__init__.py`

### Edits

Remove imports and `__all__` entries for `TopologyBuilder` and `Fragment`. Remove import of `builder`. Update module docstring to drop "deprecated forms".

Keep: `append_input`, `Topology`, `Initial`, `Join`, `RunOptions`, `RunResult`, `current_record_root`, `Budget`, `Cap`.

### Content assertions

- `sh -c '! git grep -n TopologyBuilder -- src/substrate/topology/__init__.py'`
- `sh -c '! git grep -n Fragment -- src/substrate/topology/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py` returns 0

Do not pytest `tests/topology/test_typed_topology.py` on this card: it still imports `Fragment` from `topology.topology` until cards 093–094.

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] One file.
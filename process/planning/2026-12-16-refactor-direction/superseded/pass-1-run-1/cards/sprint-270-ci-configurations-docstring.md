# Sprint 270 — the CI-configurations module opens with one plain sentence

```yaml
---
id: 270
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/ci_configurations.py`.

## scope

Replace the module docstring of `src/substrate/examples/ci_configurations.py` (lines 3–10, which name the path `examples/ci_configurations.py:debate`; no `examples/` folder exists at the repository root, the module is at `src/substrate/examples/`) with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the four tests that import the module pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/ci_configurations.py` (78 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- `CI_CONFIGURATIONS`, `record_path` and the module `__getattr__` (lines 57–78) are not changed. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/ci_configurations.py`

### Steps

1. Replace lines 3–10 with one line.

   Old:

```python
"""The CI configuration of each example whose record is committed: zero-argument factories with
deterministic stand-in Producers, no network.

`CI_CONFIGURATIONS` maps an example's name to its factory; `record_path` names the committed
record beside the example. `scripts/gen_topology_records.py` regenerates every record from here.
A module attribute named like an example builds that configuration on access, so
`substrate run --topology-module examples/ci_configurations.py:debate` runs it.
"""
```

   New:

```python
"""Builds each example whose run record is committed, with deterministic stand-in Producers."""
```

   The file becomes 71 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/ci_configurations.py` prints `"""Builds each example whose run record is committed, with deterministic stand-in Producers."""`.
- `sed -n 5p src/substrate/examples/ci_configurations.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/ci_configurations.py | tr -d ' ')" = 71` returns 0.
- `sh -c "! grep -n 'topology-module' src/substrate/examples/ci_configurations.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/ci_configurations.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/ci_configurations.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/ci_configurations.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_examples_are_declarations.py tests/examples/test_examples_through_the_command_line.py tests/examples/test_golden_master.py tests/examples/test_topology_pressure.py -q`

## observation contract

- No record changes by design; `test_golden_master.py` reruns each committed CI configuration against its record. The full record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- Importers found with `git grep -lF 'examples.ci_configurations' -- '*.py'` and `git grep -lF 'examples/ci_configurations.py'`: the four tests above, `scripts/gen_topology_records.py` and `tests/test_installed_public_examples.py` (a wheel build, run by card 278 and at chunk close).
- 95 columns, under `max-doc-length = 100`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

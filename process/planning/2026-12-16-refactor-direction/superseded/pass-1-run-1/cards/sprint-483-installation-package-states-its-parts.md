# Sprint 483 — `installation/__init__.py` states `substrate_home`

```yaml
---
id: 483
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: package statement. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/installation/__init__.py`.

## scope

Replace the header-only `src/substrate/installation/__init__.py` with a file that opens with one plain sentence, imports `substrate_home` from `.home` and lists it in `__all__`. The property to check: `substrate.installation.substrate_home is substrate.installation.home.substrate_home`, and `__all__ == ["substrate_home"]`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/installation/__init__.py` (2 lines)
- `src/substrate/installation/home.py` (11 lines; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed.
- `substrate.installation.home` stays importable: `src/substrate/__init__.py:11`, 11 files under `tests/` and 19 substrate-ui files import it, and none of them changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/installation/__init__.py`

### Steps

1. After line 2 (`# Copyright (C) 2026 Peter Laffey`) of `src/substrate/installation/__init__.py`, which is the last line, append:

```python
"""The installation package: `substrate_home`, the directory substrate keeps its state in."""

from .home import substrate_home

__all__ = ["substrate_home"]
```

   The file is then 7 lines.

### Content assertions

- `sed -n 3p src/substrate/installation/__init__.py` prints `"""The installation package: `substrate_home`, the directory substrate keeps its state in."""`.
- `test "$(wc -l < src/substrate/installation/__init__.py | tr -d ' ')" = 7` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.installation as i, substrate.installation.home as h; assert i.__all__ == ['substrate_home'] and i.substrate_home is h.substrate_home"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/installation/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/installation/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/installation/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/agents/tools/test_bash_environment.py -q`

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.installation` states its one public name, and every command above returns 0.

## notes

- Inventory instance E2 (an `__init__.py` holding only the license header).
- The package stays a package with one module, against the plan's "its module moves up a level": substrate-ui imports `substrate.installation.home` in 19 files, a submodule path that only a package serves (deck Settled C2, on the grounds of chunk 1's Settled 2).
- `home.py` imports only `os` and `pathlib`, so the eager import adds no cycle.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

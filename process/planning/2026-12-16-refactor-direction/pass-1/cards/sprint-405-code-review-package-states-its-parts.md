# Sprint 405 — `topologies/code_review/__init__.py` lists its public names in `__all__`

```yaml
---
id: 405
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: add (the package states its surface). Written against substrate `fbddbee4`, as cards 402 and 403 leave the file.

## scope

Add `__all__` to `src/substrate/topologies/code_review/__init__.py`, listing its five public names: `DEFAULT_ROLES`, `CRITIQUES`, `CritiquePosted`, `VerdictRendered`, `code_review_topology`. The property to check: the file has an `import` and an `__all__`, and every name in `__all__` is defined in it.

## prerequisites

- 402
- 403

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/code_review/__init__.py`, in full (156 lines after cards 402 and 403)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No existing line changes. `from substrate.topologies.code_review import ci_configuration` (`tests/examples/test_topology_pressure.py:24`) still works: a submodule import does not read `__all__`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/__init__.py`

### Steps

1. After line 25, `from ...topology.join import Join`, and the blank line 26 after it, insert these eight lines, so that the block is followed by one blank line and then `DEFAULT_ROLES: tuple[str, ...] = (`:

```python
__all__ = [
    "DEFAULT_ROLES",
    "CRITIQUES",
    "CritiquePosted",
    "VerdictRendered",
    "code_review_topology",
]

```

### Content assertions

- `grep -qx '__all__ = \[' src/substrate/topologies/code_review/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.code_review as m; assert m.__all__ == ['DEFAULT_ROLES', 'CRITIQUES', 'CritiquePosted', 'VerdictRendered', 'code_review_topology'] and all(hasattr(m, n) for n in m.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.code_review import ci_configuration; assert callable(ci_configuration.ci_configuration)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`code_review/__init__.py` lists its five public names in `__all__`, and every command above returns 0.

## notes

- Inventory instance T-E3 (`DECK-chunk-2-topologies.md`).
- The plan: "A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`." The file already imports; it lacked `__all__`. The order follows definition order, as `best_of_n/__init__.py` does.
- `_Vocab`, `_severity_of`, `_reviewer_factory`, `_DECISIONS`, `_decision_in` and `_judge_factory` are private (leading underscore, PEP 8) and stay out.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 1 file, one concept.

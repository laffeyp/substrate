# Sprint 237 — `conversation/__init__.py` states the package's parts

```yaml
---
id: 237
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: change (an `__init__.py` that states its package). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

Replace the docstring-only `src/substrate/examples/conversation/__init__.py` with one plain sentence, an import of the six names that modules outside the package take from `engine.py`, and an `__all__` listing them. The property to check: the file has an `import` and an `__all__`, `__all__` holds exactly the six names, each is the object `engine.py` defines, and the conversation tests, `python -m substrate.examples.conversation.score` among them, pass.

## prerequisites

- 236 (the sub-package `instruments/` states its parts first: leaves before parents)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/__init__.py` (5 lines)
- `src/substrate/examples/conversation/engine.py` (read only; the names imported)
- `src/substrate/examples/conversation/score.py` (read only; why it is not imported)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the licence header, are not changed.
- `score.py` is not imported by `__init__.py`.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/__init__.py`

### Steps

1. Replace lines 3–5 (the whole docstring).

   Old:

```python
"""The conversation engine (`engine`), its side Producers (`instruments`) and the calibration
score (`score`), used by the conversation examples (natural_conversation, debate,
prisoners_dilemma, intel_asymmetry)."""
```

   New (lines 3–21; the file becomes 21 lines):

```python
"""The turn-based conversation engine: its Topology, speakers, transcript View and Route slots."""

from substrate.examples.conversation.engine import (
    CG_SLOT,
    REPAIR_SLOT,
    TRANSCRIPT,
    conversation_topology,
    instrument,
    speakers,
)

__all__ = [
    "CG_SLOT",
    "REPAIR_SLOT",
    "TRANSCRIPT",
    "conversation_topology",
    "instrument",
    "speakers",
]
```

### Content assertions

- `sed -n 3p src/substrate/examples/conversation/__init__.py` prints `"""The turn-based conversation engine: its Topology, speakers, transcript View and Route slots."""`.
- `test "$(wc -l < src/substrate/examples/conversation/__init__.py | tr -d ' ')" = 21` returns 0.
- `sh -c "grep -qE '^(from|import) ' src/substrate/examples/conversation/__init__.py && grep -q '__all__' src/substrate/examples/conversation/__init__.py"` returns 0.
- `sh -c "! grep -q 'score' src/substrate/examples/conversation/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples.conversation as p, substrate.examples.conversation.engine as e; assert p.__all__ == ['CG_SLOT', 'REPAIR_SLOT', 'TRANSCRIPT', 'conversation_topology', 'instrument', 'speakers']; assert all(getattr(p, x) is getattr(e, x) for x in p.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -W error::RuntimeWarning -m substrate.examples.conversation.score --help`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation -q -m "not realmodel"`

## observation contract

- The pytest command reports `31 passed`, as at `fbddbee4`; `test_score_command.py` runs `python -m substrate.examples.conversation.score` in a subprocess.
- The `--help` command prints the `score` command's usage and exits 0 with RuntimeWarning raised as an error: the package does not import `score` before `runpy` runs it.
- No record changes by design: the four conversation CI configurations import the same objects from `engine.py`. The full suite, the project-wide gates and the record comparison run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The package's `__init__.py` opens with one plain sentence, imports the six names of `engine.py` that other modules use and lists them in `__all__`, and every command above returns 0.

## notes

- Direction 6 and the plan, pass 1: "A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`." This deck's Settled 2 says which names are stated and why.
- The six names are those imported from `engine.py` by modules outside the package, found with `git grep -nE "from substrate\.examples\.conversation\.engine import" -- '*.py'` at `fbddbee4`: `debate.py:15`, `intel_asymmetry.py:21`, `prisoners_dilemma.py:21` (`conversation_topology`, `speakers`), `natural_conversation.py:22-29` (`CG_SLOT`, `REPAIR_SLOT`, `TRANSCRIPT`, `conversation_topology`, `instrument`, `speakers`), and the tests under `tests/examples/conversation/`.
- `score.py` is the target of `python -m`; importing it from the package would make `runpy` warn that the module "found in sys.modules after import of package … but prior to execution" (CPython `Lib/runpy.py`, `_get_module_details`). Its names (`EXIT_CONFIG`, `score`) are taken only by `tests/examples/conversation/test_score_command.py`, from the module.
- Import order cannot cycle: `engine.py` imports `instruments.repair`, and nothing under `instruments/` imports `engine` or this package's `__init__`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

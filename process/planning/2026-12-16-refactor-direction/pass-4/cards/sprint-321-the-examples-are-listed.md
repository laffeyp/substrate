---
id: 321
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 321 — `examples/` lists every example

## scope

`__all__` of `examples/__init__.py` names the 19 example folders beside the three modules they share.

## prerequisites

- 010 (leaves the file as it is quoted here)
- 109, 118, 125, 132, 139 (the conversation engine and its four examples)
- 161, 170, 177, 188, 197 (the five loops)
- 223, 229, 236, 243, 248, 255 (the references)
- 283, 289, 296 (the three without a model)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `examples/__init__.py`, as card 010 leaves it
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The package imports none of the names it lists.

## artifact contract

### Files created

- none

### Files modified

- `examples/__init__.py`

### Edits

**`examples/__init__.py`**, the last line. Old:

```python
__all__ = ["command_line", "prompts", "responders"]
```

New:

```python
__all__ = [
    "adversarial_pair",
    "best_of_n_verified",
    "code_evolution",
    "code_synthesis",
    "command_line",
    "conversation",
    "debate",
    "ensemble",
    "fanout_review",
    "game_of_life",
    "intel_asymmetry",
    "k_means",
    "natural_conversation",
    "pair_coding",
    "pipeline",
    "prisoners_dilemma",
    "prompts",
    "recursive_decomposition",
    "research_sweep",
    "responders",
    "tool_loop",
    "word_count",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import pkgutil, examples; assert sorted(m.name for m in pkgutil.iter_modules(examples.__path__)) == examples.__all__"`
- `sh -c '! grep -nE "^(from|import) " examples/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/__init__.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a collection of independent modules lists them and imports none.

## done criteria

The list and the folder hold the same names.

## notes

The shared group listed only the modules that existed, and left the examples to this card (`CHUNKS.md`, "shared").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

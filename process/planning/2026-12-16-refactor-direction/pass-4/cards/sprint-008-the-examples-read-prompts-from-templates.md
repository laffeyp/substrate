---
id: 008
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 008 — the examples read their prompts from template files

## scope

`examples/prompts.py` is created. Its one function makes the Jinja2 environment that reads the `templates/` folder of the packages it is given, in order. `examples/__init__.py` lists the module.

## prerequisites

- 004 (installs Jinja2 with `dev`)
- 006 (creates `examples/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4, "The established way"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `examples/__init__.py`, as card 006 creates it

## signal contract

### Emits

- none; the module runs nothing

### Consumes

- the files under `context_files`

### Invariants

- A prompt reaches a model as it is written: no character of it or of a value is escaped.
- A value a template names and the caller leaves out is an error.

## artifact contract

### Files created

- `examples/prompts.py`

### Files modified

- `examples/__init__.py`

### Edits

**`examples/prompts.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Jinja2 environment of an example's prompts, read from its package's `templates/`."""

from __future__ import annotations

from jinja2 import ChoiceLoader, Environment, PackageLoader, StrictUndefined, select_autoescape


def prompt_environment(*packages: str) -> Environment:
    return Environment(
        loader=ChoiceLoader([PackageLoader(package) for package in packages]),
        undefined=StrictUndefined,
        autoescape=select_autoescape(),
        trim_blocks=True,
        lstrip_blocks=True,
    )
```

**`examples/__init__.py`**, the last line, as card 006 leaves it. Old:

```python
__all__ = ["command_line"]
```

New:

```python
__all__ = ["command_line", "prompts"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment"`
- `sh -c '! grep -n "noqa" examples/prompts.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/prompts.py examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/prompts.py examples/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,S701 examples/prompts.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/prompts.py` returns 0

## observation contract

Card 009 observes the module: the text a template renders to.

## rules

- 11: where the templates are, what a missing value does and how a tag's line is treated are decided once.
- 12: Jinja2's own loaders and `select_autoescape`; no wrapper stands between an example and `Environment`.
- 18: files are read here, and a `topology.py` is handed the environment.
- 19: a package without a `templates/` folder raises `ValueError` when the environment is made, and a missing value raises `UndefinedError` when the prompt is rendered.

## done criteria

`prompt_environment("examples.debate", "examples.conversation")` gives an environment that looks for a template in the first package and then in the second.

## notes

Ruff's `S701` fires on an `Environment` that states no `autoescape`. `select_autoescape()` meets it, and it is also right for a prompt: it turns escaping on for names that end in `.html`, `.htm` and `.xml` and leaves it off for others, so a `.j2` file renders as it is written. A probe showed both: ruff reports the plain `Environment` and not this one, and `Hello <{{ name }}>` with the name `a & b` renders to `Hello <a & b>`.

`trim_blocks` and `lstrip_blocks` together take the whole line of a block tag out of the text (Jinja2 documentation, "Whitespace Control").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.

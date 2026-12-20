---
id: 554
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 554 — the profile of a text stays at its module

*Committed in substrate-ui.*

## scope

The face of `text_measurement/` stops giving the function `profile`, which hides the module `profile` beside it. Every importer takes the function from `text_measurement.profile`. The docstring of the face loses its history.

## prerequisites

- 419 (changes the imports of some importers)
- 551

## context_files

- `../standards/python-form.md`, rules 5 and 8
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/text_measurement/__init__.py`
- `topologies/session/language_analysis/lines.py` and `producer.py`, their imports

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function is the same object at both paths.
- `lines.py` and `producer.py` still bind the name `profile`; `test_language_producer.py` replaces it in `producer`.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/__init__.py`
- by the command: `lines.py`, `producer.py`, `tests/language/test_catalog.py`, `test_language_measures_304.py`, `test_language_windows_306.py`, `test_profile_instrument.py` and `tests/orchestration/language/test_language_lines.py`

### Edits

1. The importers:

```
git grep -lzP '\btext_measurement import profile$' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' |
  xargs -0 perl -pi -e 's/\btext_measurement import profile$/text_measurement.profile import profile/'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

2. **`topologies/session/language_analysis/text_measurement/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measures of a text's form and of its words against word lists, as pure functions."""

from topologies.session.language_analysis.text_measurement.profile import (
    LIBRARY_VERSION,
    Instrument,
    Params,
    Profile,
)
from topologies.session.language_analysis.text_measurement.text import (
    PREPROCESSING,
    Parsed,
    Token,
    TokenKind,
    parse,
    words,
)

__all__ = [
    "LIBRARY_VERSION",
    "PREPROCESSING",
    "Instrument",
    "Params",
    "Parsed",
    "Profile",
    "Token",
    "TokenKind",
    "parse",
    "words",
]
```

### Content assertions

- `sh -c '! git grep -nP "text_measurement import .*\bprofile\b" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `uv run --project . python -c 'from types import ModuleType; from topologies.session.language_analysis import text_measurement; assert isinstance(text_measurement.profile, ModuleType)'`

### Command exit codes

- `uv run --project . ruff check topologies tests` returns 0
- `uv run --project . ruff format --check topologies tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/language_analysis/text_measurement/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/text_measurement/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/language tests/orchestration/language tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a package never gives a function under the name of one of its own modules.
- 8: the docstring says what the package holds, and no sprint.

## done criteria

`text_measurement.profile` is the module, and one path gives the function.

## notes

The imports of `lines.py` and `producer.py` are quoted in cards 560 and 561 as this command leaves them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One face and its importers by one command, one concept.

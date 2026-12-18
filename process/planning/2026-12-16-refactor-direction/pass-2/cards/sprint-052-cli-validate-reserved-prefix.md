# Sprint 052 — `substrate validate` asks `is_reserved`

---
id: 052
status: pending
phase: 2
pass_kind: architecture
---

## scope

`cli/validate.py` asks `is_reserved` whether a subscribed kind is a lifecycle kind, for Triggers and for Routes. The checkable property: the string `"substrate."` is not in the file.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 6
- `src/substrate/event/kinds.py`
- `src/substrate/cli/validate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- a Trigger or Route on a kind no Producer declares is still a failure, unless the kind is reserved

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/validate.py`

### Edits

Lines 9–11, old:

```python
import click

from . import main
```

New:

```python
import click

from substrate.event.kinds import is_reserved

from . import main
```

Lines 40–48, old:

```python
    for t in reg.triggers:
        for kind in sorted(t.subscription.kinds):
            if not kind.startswith("substrate.") and kind not in declared:
                failures.append(
                    f"trigger {t.id!r} subscribes to kind {kind!r}, which no Producer declares"
                )
    for r in reg.routes:
        for kind in sorted(r.subscription.kinds):
            if not kind.startswith("substrate.") and kind not in declared:
```

New:

```python
    for t in reg.triggers:
        for kind in sorted(t.subscription.kinds):
            if not is_reserved(kind) and kind not in declared:
                failures.append(
                    f"trigger {t.id!r} subscribes to kind {kind!r}, which no Producer declares"
                )
    for r in reg.routes:
        for kind in sorted(r.subscription.kinds):
            if not is_reserved(kind) and kind not in declared:
```

### Content assertions

- `grep -Fq "from substrate.event.kinds import is_reserved" src/substrate/cli/validate.py` returns 0
- `sh -c 'test "$(grep -Fc "not is_reserved(kind)" src/substrate/cli/validate.py)" -eq 2'` returns 0
- `sh -c '! grep -Fq "\"substrate.\"" src/substrate/cli/validate.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_command_line.py -k validate` returns 0

## rules

- 12 and 16: `if not is_reserved(kind) and kind not in declared:` asks the one function that knows the prefix.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file writes no prefix, and the checks return 0.

## notes

Existing piece used: `is_reserved` in `event/kinds.py`. The command is touched on two lines and keeps the rest of its body; pass 4 rewrites the command line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

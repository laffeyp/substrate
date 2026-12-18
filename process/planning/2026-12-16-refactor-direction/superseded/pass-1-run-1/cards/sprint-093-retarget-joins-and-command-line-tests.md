# Sprint 093 — `tests/library/test_joins.py` and `tests/command_line/test_command_line.py` import from the new places

```yaml
---
id: 093
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `tests/library/test_joins.py` that name `substrate._support.names`, `substrate.view.definition` or `substrate.view.standard`, and the five places in `tests/command_line/test_command_line.py` that name `substrate.producer.definition`: one module-level import, and four lines of topology-module source the tests write to disk and load through the command line (two inside the multi-line strings `_PAUSE_RESUME_MODULE` and `_VALIDATE_MODULE`, two inside string literals passed to `write_text`). Each names the module that holds the thing when pass 1 ends: `substrate.names`, `substrate.view`, `substrate.producer`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `view.standard`, as an import or as text, and both still collect and pass the same 31 tests.

## prerequisites

- 004 (`ViewName` in `substrate.names`)
- 046 (`View`), 047 (`KindBuffer` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053. Card 124, which removes `producer/definition.py`, searches `tests` for `producer\.definition` and needs these five lines moved.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/library/test_joins.py` (103 lines)
- `tests/command_line/test_command_line.py` (459 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines below change; each file keeps its line count (103 and 459).
- No test is removed, skipped or renamed: `test_joins.py` keeps its five test functions, `test_command_line.py` its 26.
- In `test_joins.py`, lines 14 (`substrate.topology.join`, which keeps its place) and 16 (`from substrate.trigger import Ctx`) stay.
- In `test_command_line.py`, every other line of the two module strings and the two `write_text` calls stays, and so do lines 9–11 and 13–19.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/library/test_joins.py`
- `tests/command_line/test_command_line.py`

### Steps

1. In `tests/library/test_joins.py`, change line 15.

   Old:

```python
from substrate._support.names import ViewName
```

   New:

```python
from substrate.names import ViewName
```

2. In the same file, change lines 17–18.

   Old:

```python
from substrate.view.definition import View
from substrate.view.standard import KindBuffer
```

   New:

```python
from substrate.view import View
from substrate.view import KindBuffer
```

3. In `tests/command_line/test_command_line.py`, change line 12 (a module-level import) and line 27 (a line of the string `_PAUSE_RESUME_MODULE`, at column 0). Both read the same.

   Old (each of lines 12 and 27):

```python
from substrate.producer.definition import Producer
```

   New (each of lines 12 and 27):

```python
from substrate.producer import Producer
```

4. In the same file, change line 199, inside `test_run_topology_module_with_future_annotations_and_dataclass`. It is a string literal indented eight spaces.

   Old:

```python
        "from substrate.producer.definition import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
```

   New:

```python
        "from substrate.producer import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
```

5. In the same file, change line 300, inside `test_validate_module`. It is a string literal indented eight spaces, and reads as line 199 reads.

   Old:

```python
        "from substrate.producer.definition import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
```

   New:

```python
        "from substrate.producer import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
```

6. In the same file, change line 350, a line of the string `_VALIDATE_MODULE`, at column 0.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|view\.standard' tests/library/test_joins.py tests/command_line/test_command_line.py"` returns 0.
- `grep -c '^from substrate.names import ViewName$' tests/library/test_joins.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/library/test_joins.py` prints `1`.
- `grep -c '^from substrate.view import KindBuffer$' tests/library/test_joins.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/command_line/test_command_line.py` prints `3` (lines 12, 27 and 350).
- `grep -c '"from substrate.producer import Producer\\nfrom substrate.topology.definition import Initial, Topology\\n"' tests/command_line/test_command_line.py` prints `2` (lines 199 and 300).
- `test "$(wc -l < tests/library/test_joins.py)" -eq 103 && test "$(wc -l < tests/command_line/test_command_line.py)" -eq 459` returns 0.
- `grep -cE '^def test_' tests/library/test_joins.py` prints `5`; the same for `tests/command_line/test_command_line.py` prints `26`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_joins.py tests/command_line/test_command_line.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_joins.py tests/command_line/test_command_line.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_joins.py tests/command_line/test_command_line.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_joins.py tests/command_line/test_command_line.py -q` reports `31 passed`. Four of the command-line tests write a topology module from the changed strings and load it through `substrate run`, `substrate resume` or `substrate validate` (`test_cli_resume_continues_paused_run`, `test_run_topology_module_with_future_annotations_and_dataclass`, `test_validate_module`, the three `test_cli_validate_*`), so the new string lines are run, not only read.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names an old chunk-1 path as an import or as text, both pass their 31 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. "Chunk 1b corrections" (what chunks 1c and 1d need) lists the two string references at lines 199 and 300. Reading the file in full found two more, lines 27 and 350, at column 0 inside the triple-quoted strings `_PAUSE_RESUME_MODULE` and `_VALIDATE_MODULE`; the deck records this under "Chunk 1d corrections", 1. All four are text that becomes a module when a test writes it out, so all four change.
- `test_joins.py` keeps two separate `from substrate.view import ...` lines, one statement per changed line ("Chunk 1c corrections", 6).
- Lines 199 and 300 run past 100 columns before and after the change; `ruff` here selects no line-length rule (`pyproject.toml`, `[tool.ruff.lint]`), and `ruff format` does not split string literals, so both checks pass as they do today.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

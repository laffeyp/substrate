# Sprint 095 — `tests/agents/models/test_command_line_responder_errors.py` and `tests/agents/models/test_metering.py` import from the new places

```yaml
---
id: 095
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/agents/models/test_command_line_responder_errors.py` that names `substrate._support.errors`, and the import in `tests/agents/models/test_metering.py` that names `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions` and `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same eight tests.

## prerequisites

- 001 (`describe_error` in `substrate.exceptions`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_responder_errors.py` (31 lines)
- `tests/agents/models/test_metering.py` (119 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (31 and 119).
- No test is removed, skipped or renamed: `test_command_line_responder_errors.py` keeps its two test functions, `test_metering.py` its six.
- The imports of `substrate.models.*`, `substrate.record.*`, `substrate.runtime.execution`, `substrate.termination.recipes` and `substrate.topology.definition` stay; none of those modules moves in chunk 1.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_command_line_responder_errors.py`
- `tests/agents/models/test_metering.py`

### Steps

1. In `tests/agents/models/test_command_line_responder_errors.py`, change line 12.

   Old:

```python
from substrate._support.errors import describe_error
```

   New:

```python
from substrate.exceptions import describe_error
```

2. In `tests/agents/models/test_metering.py`, change line 28.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_metering.py"` returns 0.
- `grep -c '^from substrate.exceptions import describe_error$' tests/agents/models/test_command_line_responder_errors.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/agents/models/test_metering.py` prints `1`.
- `test "$(wc -l < tests/agents/models/test_command_line_responder_errors.py)" -eq 31 && test "$(wc -l < tests/agents/models/test_metering.py)" -eq 119` returns 0.
- `grep -cE '^(async )?def test_' tests/agents/models/test_command_line_responder_errors.py` prints `2`; the same for `tests/agents/models/test_metering.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_metering.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_metering.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_metering.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_metering.py -q` reports `8 passed`. No network or model is needed: the Ollama tests parse a literal response dict, and the run uses `DeterministicResponder`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their eight tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The folder `tests/agents/models/` tests `src/substrate/models/`, which is chunk 2's; this card changes only the two chunk-1 imports.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

# Sprint 087 — `tests/kernel/test_resume.py` and `tests/kernel/test_robustness_failures.py` import from the new places

```yaml
---
id: 087
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/test_resume.py` that take `RegistrationError` from `substrate.topology.registration` or name `substrate.producer.definition`, and the three in `tests/kernel/test_robustness_failures.py` that name `substrate._support.names`, take `RegistrationError` from `substrate.topology.registration`, or name `substrate.view.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.topology.exceptions`, `substrate.producer`, `substrate.names`, `substrate.view`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `registration import`, and both still collect and pass the same thirteen tests.

## prerequisites

- 004 (`ViewName` in `substrate.names`), 010 (`substrate.topology.exceptions`)
- 046 (`View` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- 074, 075 (the helper modules both files import, `tests/support/pause_resume.py` and `tests/kernel/robustness_topologies.py`, already take the parts from the packages; this card needs nothing from them, and they need nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_resume.py` (188 lines)
- `tests/kernel/test_robustness_failures.py` (96 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (188 and 96).
- No test is removed, skipped or renamed: `test_resume.py` keeps its six test functions, `test_robustness_failures.py` its seven.
- In `test_resume.py`, lines 22–27 (`substrate.termination.recipes`), 28 (`substrate.topology.definition`), 30–31 and 32–39 stay.
- In `test_robustness_failures.py`, lines 7–10, 13 and 14–22 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_resume.py`
- `tests/kernel/test_robustness_failures.py`

### Steps

1. In `tests/kernel/test_resume.py`, change line 21.

   Old:

```python
from substrate.topology.registration import RegistrationError
```

   New:

```python
from substrate.topology.exceptions import RegistrationError
```

2. In the same file, change line 29.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

3. In `tests/kernel/test_robustness_failures.py`, change line 6.

   Old:

```python
from substrate._support.names import ViewName
```

   New:

```python
from substrate.names import ViewName
```

4. In the same file, change lines 11–12.

   Old:

```python
from substrate.topology.registration import RegistrationError
from substrate.view.definition import View
```

   New:

```python
from substrate.topology.exceptions import RegistrationError
from substrate.view import View
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|registration import' tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py"` returns 0.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_resume.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_resume.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/kernel/test_robustness_failures.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_robustness_failures.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/kernel/test_robustness_failures.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_resume.py)" -eq 188 && test "$(wc -l < tests/kernel/test_robustness_failures.py)" -eq 96` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_resume.py` prints `6`; the same for `tests/kernel/test_robustness_failures.py` prints `7`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py -q` reports `13 passed`. `test_resume_frame_stream_is_pinned` compares against `tests/fixtures/characterization/resume.frames.json`, which does not change.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support`, `producer.definition`, `view.definition` or `topology.registration`, both pass their thirteen tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk, and two of the four files "Chunk 1c corrections" left to chunk 1d for `RegistrationError`.
- `RegistrationError` is still importable from `substrate.topology.registration` after card 010 (that module imports it back), so the old line would keep working; it is moved because it names a module that does not define the class.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

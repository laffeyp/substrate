# Sprint 073 — the reference walkthrough and `scripts/run_tool_agent.py` import the kind vocabulary from `event`

```yaml
---
id: 073
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/examples/spec_references/walkthrough.py` and the one in `scripts/run_tool_agent.py` that name `substrate._support.kinds`, so they name `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 002 (the kind vocabulary and `RunStatus` in `substrate.event`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/walkthrough.py` (204 lines)
- `scripts/run_tool_agent.py` (128 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/walkthrough.py`
- `scripts/run_tool_agent.py`

### Steps

1. In `src/substrate/examples/spec_references/walkthrough.py`, change line 27, the first line of a six-line import. Its four names (`INPUT_BUILD_FAILED`, `PRODUCER_CANCELLED`, `PRODUCER_EMITTED_INVALID`, `TERMINATION_MATCHED`) and its `)` on line 32 stay.

   Old:

```python
from substrate._support.kinds import (
```

   New:

```python
from substrate.event import (
```

2. In `scripts/run_tool_agent.py`, change line 29.

   Old:

```python
from substrate._support.kinds import RunStatus
```

   New:

```python
from substrate.event import RunStatus
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/examples/spec_references/walkthrough.py scripts/run_tool_agent.py"` returns 0.
- `grep -c '^from substrate.event import ($' src/substrate/examples/spec_references/walkthrough.py` prints `1`.
- `grep -c '^from substrate.event import RunStatus$' scripts/run_tool_agent.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as e, substrate.examples.spec_references.walkthrough as w; assert w.PRODUCER_CANCELLED == e.PRODUCER_CANCELLED == 'substrate.ProducerCancelled' and w.TERMINATION_MATCHED == e.TERMINATION_MATCHED"` returns 0.
- `uv run --locked --extra dev --python 3.12 python scripts/run_tool_agent.py --help` returns 0. (The script's imports run before `argparse` prints its help.)

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/walkthrough.py scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/walkthrough.py scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/scripts/test_run_tool_agent.py tests/examples/spec_references/test_reference_topologies.py -q`

`mypy` checks `src/substrate` only (`pyproject.toml`, `[tool.mypy] files`), so it is run on the one changed file under it; `scripts/run_tool_agent.py` is covered by `ruff`, its `--help` assertion and its test.

## observation contract

- No record changes by design; the walkthrough runner and the script write no committed record. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `scripts/run_tool_agent.py` is the one file under `scripts/` among them.
- The walkthrough runner calls real local models and has no test of its own; importing it is the check, and at `888e2f70` `import substrate.examples.spec_references.walkthrough` returns 0 under `--extra dev`.
- Both docstrings cite section marks or a module path that has since moved (`python -m examples.spec_references.walkthrough`). They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

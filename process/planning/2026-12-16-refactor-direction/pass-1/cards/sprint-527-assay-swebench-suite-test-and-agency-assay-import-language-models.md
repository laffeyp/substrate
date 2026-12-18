# Sprint 527 — the SWE-bench suite test and the agency-assay script import language_models

```yaml
---
id: 527
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +20. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 173, merged at `fbddbee4`, gave `test_assay_swebench_suite.py` its docstring; no card changes `research/scripts/agency_assay.py`.

## scope

Change the `substrate.models` import of `research/tests/swebench/test_assay_swebench_suite.py` and of `research/scripts/agency_assay.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, the suite test passes, and the script still compiles.

## prerequisites

- 391 (and through it 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_assay_swebench_suite.py` (66 lines)
- `research/scripts/agency_assay.py` (248 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench_suite.py`
- `research/scripts/agency_assay.py`

### Steps

1. In `research/tests/swebench/test_assay_swebench_suite.py`, replace line 38, indented four spaces (an import inside `test_solver_topology_from_payload_returns_a_topology`).

   Old:

```python
    from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
    from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. In `research/scripts/agency_assay.py`, replace line 32.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/tests/swebench/test_assay_swebench_suite.py research/scripts/agency_assay.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/tests/swebench/test_assay_swebench_suite.py research/scripts/agency_assay.py"` returns 0.
- `sed -n 38p research/tests/swebench/test_assay_swebench_suite.py` prints `    from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 32p research/scripts/agency_assay.py` prints `from substrate.language_models.ollama.responder import OllamaResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench_suite.py research/scripts/agency_assay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench_suite.py research/scripts/agency_assay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_suite.py -q`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/agency_assay.py`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.language_models.ollama.responder, substrate.topologies.tool_loop.topology, substrate.tools.suite"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`. `py_compile` prints nothing. The script needs a live Ollama model to run, so the last command checks that the modules it imports from `substrate` resolve; no test imports the script (`git grep -l agency_assay -- '*.py'` prints only the script itself).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The test and the script import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). The suite test imports `research.swebench.arms`, which card 530 retargets.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

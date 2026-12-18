# Sprint 529 — the SWE-bench run and flask-solve scripts import language_models

```yaml
---
id: 529
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +22. Written against substrate `fbddbee4` as cards 369–391 leave it. Card 157, merged at `fbddbee4`, gave `flask_solve.py` its docstring; no card changes `assay_swebench_run.py`.

## scope

Change the `substrate.models` import of `research/scripts/assay_swebench_run.py` and of `research/scripts/flask_solve.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both compile.

## prerequisites

- 391 (and through it 375, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/assay_swebench_run.py` (115 lines)
- `research/scripts/flask_solve.py` (169 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_swebench_run.py`
- `research/scripts/flask_solve.py`

### Steps

1. In `research/scripts/assay_swebench_run.py`, replace line 28.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402
```

2. In `research/scripts/flask_solve.py`, replace line 102, indented four spaces (an import inside `main`).

   Old:

```python
    from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
```

   New:

```python
    from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage
```

3. `uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_swebench_run.py research/scripts/flask_solve.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/scripts/assay_swebench_run.py research/scripts/flask_solve.py"` returns 0.
- `sed -n 28p research/scripts/assay_swebench_run.py` prints `from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402`.
- `sed -n 102p research/scripts/flask_solve.py` prints `    from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_swebench_run.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_swebench_run.py research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_swebench_run.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/flask_solve.py`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.language_models.ollama.responder import OllamaResponder; from substrate.language_models.model_call import ModelRequest, ModelResponse, ModelUsage"`

No pytest command: no test imports either script (`git grep -lE 'assay_swebench_run|flask_solve' -- '*.py'` prints only `research/scripts/assay_swebench_run.py`, which names itself). Both import `datasets`, which the dev environment does not install, and need Docker, git and the network to run; `py_compile` checks that each parses, and the last command that the new import lines resolve. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- Both `py_compile` commands exit 0 and print nothing.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

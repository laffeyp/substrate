# Sprint 528 — the container-run and host-run assay scripts import language_models

```yaml
---
id: 528
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +21. Written against substrate `fbddbee4` as cards 369–391 leave it; no card changes either file before this one.

## scope

Change the `substrate.models` import of `research/scripts/assay_container_run.py` and of `research/scripts/assay_host_run.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both compile.

## prerequisites

- 391 (and through it 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/assay_container_run.py` (92 lines)
- `research/scripts/assay_host_run.py` (89 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; each keeps its `# noqa: E402`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_container_run.py`
- `research/scripts/assay_host_run.py`

### Steps

1. In `research/scripts/assay_container_run.py`, replace line 19, and in `research/scripts/assay_host_run.py`, replace line 21. Both lines read the same.

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402
```

2. `uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_container_run.py research/scripts/assay_host_run.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' research/scripts/assay_container_run.py research/scripts/assay_host_run.py"` returns 0.
- `sed -n 19p research/scripts/assay_container_run.py` prints `from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402`.
- `sed -n 21p research/scripts/assay_host_run.py` prints `from substrate.language_models.ollama.responder import OllamaResponder  # noqa: E402`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_container_run.py research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_container_run.py research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_container_run.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.language_models.ollama.responder import OllamaResponder"`

No pytest command: no test imports either script (`git grep -lE 'assay_container_run|assay_host_run' -- '*.py'` prints only the two scripts themselves, `research/scripts/assay_container_run.py` and `research/scripts/assay_host_run.py`). Both import `datasets` at the top, which the dev environment does not install (`import datasets` raises `ModuleNotFoundError`), and need Docker and a live model to run; `py_compile` checks that each still parses, and the last command that the new import line resolves. No `mypy` command: `mypy` checks `src/substrate` only.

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

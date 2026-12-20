---
id: 406
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 406 — the assay page reads the assay package

*Committed in substrate-ui.*

## scope

`substrate_boundary.py` imports the formats of an assay's files from `substrate_assays`, and the test of the assay's route names that package in its description.

## prerequisites

- 1145 (completes the installation checks for the substrate that has the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `substrate_boundary.py`, as card 405 leaves it
- `tests/test_assay_report_route.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The six names are the same objects at both paths.

## artifact contract

### Files created

- none

### Files modified

- `substrate_boundary.py`
- `tests/test_assay_report_route.py`

### Edits

```
perl -pi -e 's/\bsubstrate\.evaluation\b/substrate_assays/g' substrate_boundary.py tests/test_assay_report_route.py
```

### Content assertions

- `sh -c '! git grep -n "substrate\.evaluation" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `grep -q '^from substrate_assays.assay_format import ($' substrate_boundary.py`

### Command exit codes

- `uv run --project . ruff check substrate_boundary.py tests/test_assay_report_route.py` returns 0
- `uv run --project . ruff format --check substrate_boundary.py tests/test_assay_report_route.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_assay_report_route.py tests/test_substrate_import_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the app and the research read one definition of the files.

## done criteria

No Python of the app names `substrate.evaluation`.

## notes

Card 419 moves the import to `daemon/runs/routes_records.py`, which uses it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

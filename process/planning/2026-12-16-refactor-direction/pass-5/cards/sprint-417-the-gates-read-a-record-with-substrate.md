---
id: 417
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 417 — the gates read a record with substrate itself

*Committed in substrate-ui.*

## scope

The Python written inside three gates of the harness imports `read_record` from `substrate`, and the two names of the handoff setting from `topologies.session.session_vocabulary.controls`. The test that resolves such imports reads those of `substrate` too.

## prerequisites

- 1145 (completes the installation checks for the substrate the test resolves imports against)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `harness/shakeout/handoff_live.ts`
- `harness/shakeout/topologies_live.ts`, lines 168–186
- `harness/file_service_parity.ts`, lines 4895–4910
- `tests/test_harness_embedded_python.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each snippet prints what it prints today.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/handoff_live.ts`, `harness/shakeout/topologies_live.ts`, `harness/file_service_parity.ts`
- `tests/test_harness_embedded_python.py`

### Edits

1. **`harness/shakeout/handoff_live.ts`**, line 86, the beginning of its text. Old:

```
"import sys; from substrate_boundary import HANDOFF_TEXTS, read_record, HandoffPosition as H; t =
```

New:

```
"import sys; from substrate import read_record; from topologies.session.session_vocabulary.controls import HANDOFF_TEXTS, HandoffPosition as H; t =
```

2. The other three places:

```
perl -pi -e 's/\bfrom substrate_boundary import read_record\b/from substrate import read_record/' harness/shakeout/handoff_live.ts harness/shakeout/topologies_live.ts harness/file_service_parity.ts
```

3. **`tests/test_harness_embedded_python.py`**, line 16. Old:

```python
    r"from ((?:daemon|topologies|launch|command_line|substrate_boundary)[\w.]*) import ([\w, ]+)"
```

New:

```python
    r"from ((?:daemon|topologies|launch|command_line|substrate)[\w.]*) import ([\w, ]+)"
```

### Content assertions

- `sh -c '! git grep -n "substrate_boundary" -- "*.ts" "*.tsx" "*.js" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)electron-builder.config.js"'`
- `sh -c 'test "$(git grep -h "from substrate import read_record" -- "harness/*.ts" | wc -l)" -eq 4'`
- The first snippet's imports resolve where the gate runs it, in substrate's environment and the app's folder: `uv run --project ../substrate python -c 'from substrate import read_record; from topologies.session.session_vocabulary.controls import HANDOFF_TEXTS, HandoffPosition as H; assert HANDOFF_TEXTS[H("rare")]'`

### Command exit codes

- `npx tsc -p harness` returns 0
- `npx eslint harness/shakeout/handoff_live.ts harness/shakeout/topologies_live.ts harness/file_service_parity.ts` returns 0
- `npx prettier --check harness/shakeout/handoff_live.ts harness/shakeout/topologies_live.ts harness/file_service_parity.ts` returns 0
- `uv run --project . ruff check tests/test_harness_embedded_python.py` returns 0
- `uv run --project . ruff format --check tests/test_harness_embedded_python.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/test_harness_embedded_python.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The test imports every name a snippet imports, `read_record` among them. The three gates drive the app's window, two of them with a live model, and run at the close of the pass (G1).

## rules

- 11: a gate that reads a record needs the library alone, and no module of the app.
- 12: `read_record` is the library's.

## done criteria

No TypeScript of the app names `substrate_boundary`, but the list of files the package ships, which card 419 changes.

## notes

`[\w.]*` in the pattern follows `substrate`, so it also matches the packages beside it, such as `substrate_tools`.

Four files change, for one name in three of them. The group `harness` cuts `file_service_parity.ts`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One name in three gates and the test that reads them, one concept.

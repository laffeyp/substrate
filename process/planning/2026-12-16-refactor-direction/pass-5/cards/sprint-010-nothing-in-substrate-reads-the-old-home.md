---
id: 010
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 010 — nothing in substrate reads the old path of `substrate_home`

## scope

The eleven test modules that import `substrate.installation.home` import `substrate.utils`, and `pyproject.toml` no longer names the old path.

## prerequisites

- 006 (changes `pyproject.toml`)
- 008, 009

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, as card 006 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/installation/` stays, because substrate-ui imports it until the group `app-imports` has moved it.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- by the command below, one line in each of: `tests/support/tool_argument_suite.py`, `tests/support/tool_loop.py`, `tests/tools/test_argument_decode.py`, `tests/tools/test_background_commands.py`, `tests/tools/test_background_task_table.py`, `tests/tools/test_bash_cut_marker.py`, `tests/tools/test_bash_deadline.py`, `tests/tools/test_bash_environment.py`, `tests/tools/test_read_tool_arguments.py`, `tests/tools/test_tool_schemas.py`, `tests/topologies/tool_loop/test_tool_progress.py`

### Edits

1. The imports, from the root of the repository:

```
git grep -lz 'from substrate\.installation\.home import' -- tests |
  xargs -0 perl -pi -e 's/^from substrate\.installation\.home import/from substrate.utils import/'
```

2. **`pyproject.toml`**, line 169 at `de6c351f`. The line goes:

```toml
"src/substrate/installation/**" = ["ANN401"]
```

3. **`pyproject.toml`**, line 226 at `de6c351f`, inside the row of the helpers. Old:

```
substrate.producer.error_to_event | substrate.installation.home | substrate.evaluation.assay_format
```

New:

```
substrate.producer.error_to_event | substrate.evaluation.assay_format
```

4. **`pyproject.toml`**, line 284 at `de6c351f`. The line goes:

```toml
  "substrate.installation.home",
```

5. **`pyproject.toml`**, lines 334 and 341 at `de6c351f`, the `source_modules` of two contracts. In each, the old text stands once. Old:

```
"substrate.record.replay", "substrate.installation.home", "substrate.evaluation.assay_format"
```

New:

```
"substrate.record.replay", "substrate.evaluation.assay_format"
```

### Content assertions

- `sh -c '! git grep -n "substrate.installation" -- ":(exclude)process" ":(exclude)src/substrate/installation"'`

### Command exit codes

- `sh -c 'git diff --name-only -z -- "*.py" | xargs -0 uv run --locked --extra dev --python 3.12 ruff check'` returns 0
- `sh -c 'git diff --name-only -z -- "*.py" | xargs -0 uv run --locked --extra dev --python 3.12 ruff format --check'` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/installation` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/tools tests/topologies/tool_loop/test_tool_progress.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: every user in this repository reads the one definition.

## done criteria

Only `src/substrate/installation/` names the old path, and the group `closing` can remove it once substrate-ui has moved.

## notes

One command rewrites one import in eleven files, which `CHUNKS.md` allows for a folder that moves whole. The commands that read `git diff` run before the commit, while the changes are not staged.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One settings file and one command, one concept.

# Sprint 001 — take the NOTE strings out of `producer/embedded.py` and `cli/__init__.py`

```yaml
---
id: 001
status: pending
phase: 1
pass_kind: architecture
kind: remove
---
```

## scope

Restore `src/substrate/producer/embedded.py` and `src/substrate/cli/__init__.py` to their content at commit `4176a037`, the commit before `bdce0725` added a NOTE string to each. In both files the NOTE string stands between the module docstring and `from __future__ import annotations`, which Python refuses (`SyntaxError: from __future__ imports must occur at the beginning of the file`), so `import substrate` and `import substrate.cli` fail at `b8499c75`. The NOTE text stays readable at `bdce0725` and is copied in full in `pass-1/INVENTORY.md`, section "The NOTE comments". The property to check: both files compile and equal their `4176a037` content.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/embedded.py`
- `src/substrate/cli/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- No line other than the NOTE string and its surrounding blank lines changes: `git diff 4176a037 -- <file>` is empty for both files.
- `process/signals/current.json` is not modified.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py` — run `git checkout 4176a037 -- src/substrate/producer/embedded.py`. This removes lines 44–48 (a blank line and the string that opens `NOTE: This seems like an idea that's also over complicated.`).
- `src/substrate/cli/__init__.py` — run `git checkout 4176a037 -- src/substrate/cli/__init__.py`. This removes lines 5–9 (a blank line and the string that opens `NOTE: what is the cli used for?`).

### Content assertions

- `git diff --quiet 4176a037 -- src/substrate/producer/embedded.py src/substrate/cli/__init__.py` returns 0.
- `grep -c "NOTE:" src/substrate/producer/embedded.py` prints `1` (the line `OPERATOR NOTE:` of the docstring, which stays).
- `grep -c "NOTE: what is the cli" src/substrate/cli/__init__.py` prints `0`.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python -m py_compile src/substrate/producer/embedded.py src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check src/substrate/producer/embedded.py src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check .` returns 1 and `uv run --locked --extra dev --python 3.12 ruff format --check .` returns 1 until sprint 009 closes: the sixteen files of sprints 002–009 still hold their NOTE strings. They are graded at sprint 009.
- No test runs yet: `import substrate` still fails on `src/substrate/runtime/lifecycle_events.py` until sprint 002 closes.

## observation contract

The run-record comparison `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` cannot start until sprint 002 closes (it imports `substrate`). It is run at sprint 002 and at every later sprint. No record changes.

## done criteria

Both files compile and are byte-identical to their `4176a037` content.

## notes

`4176a037` is the parent of `bdce0725`. Sprints 001–009 together return the eighteen files `bdce0725` touched to that content. The working agreement's Comments rule allows one description at the top of a file and nothing else; `scripts/strip_comments.py --check` fails on these strings.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files modified, one concept.

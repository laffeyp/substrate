# Sprint 009 — take the NOTE strings out of `evaluation/__init__.py` and `examples/__init__.py`; the gates return to green

```yaml
---
id: 009
status: pending
phase: 1
pass_kind: architecture
kind: remove
---
```

## scope

Restore `src/substrate/evaluation/__init__.py` and `src/substrate/examples/__init__.py` to their content at commit `4176a037` (two licence lines each), the commit before `bdce0725` added a NOTE string to each. These are the last two of the eighteen files; after this sprint `git diff --quiet 4176a037 -- src/substrate` returns 0 and every repository-wide gate returns 0. The NOTE text stays readable at `bdce0725` and is copied in `pass-1/INVENTORY.md`, section "The NOTE comments". The property to check: `ruff check .`, `ruff format --check .`, `mypy`, `lint-imports`, the whole test suite and the run-record comparison all return 0.

## prerequisites

- 008

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/evaluation/__init__.py`
- `src/substrate/examples/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `git diff 4176a037 -- src/substrate` is empty.
- `process/signals/current.json` is not modified.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/evaluation/__init__.py` — run `git checkout 4176a037 -- src/substrate/evaluation/__init__.py`. This removes lines 3–7 (the string that opens `NOTE: Why are there so many empty inits?`).
- `src/substrate/examples/__init__.py` — run `git checkout 4176a037 -- src/substrate/examples/__init__.py`. This removes lines 3–15 (the string that opens `NOTE: This is poorly organized`).

### Content assertions

- `git diff --quiet 4176a037 -- src/substrate` returns 0.
- `grep -rc "NOTE:" src/substrate --include='*.py' | grep -v ":0$"` prints exactly two lines, `src/substrate/cli/conformance.py:2` and `src/substrate/producer/embedded.py:1`: the two `NOTE:` words `substrate conformance` prints, and `OPERATOR NOTE:` in a docstring.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `python scripts/strip_comments.py --check` returns 0
- `mypy` returns 0 (`Success: no issues found in 164 source files`)
- `lint-imports` returns 0 (`Contracts: 8 kept, 0 broken.`)
- `python -m pytest -q` returns 0 (on 2026-12-16 at this content: `1480 passed, 9 skipped`; about 8 minutes)
- `substrate conformance --no-perf` returns 0 (`15 passed, 0 failed, 1 deferred, 1 skipped`)

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

The eighteen files `bdce0725` touched equal their `4176a037` content, and the safety net of the plan (tests, conformance, records) is green; every later sprint of pass 1 starts from this state.

## notes

`4176a037` is the parent of `bdce0725`. The full suite takes about eight minutes; it is run here because this sprint is the first at which every gate can pass.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files modified, one concept.

# Sprint 007 — take the NOTE strings out of `topology/definition.py` and `topology/registration.py`

```yaml
---
id: 007
status: pending
phase: 1
pass_kind: architecture
kind: remove
---
```

## scope

Restore `src/substrate/topology/definition.py` and `src/substrate/topology/registration.py` to their content at commit `4176a037`, the commit before `bdce0725` added two NOTE strings to `definition.py` and a NOTE paragraph inside the docstring of `registration.py`. `scripts/strip_comments.py --check`, `ruff check` (W505) and `ruff format --check` fail on them. The NOTE text stays readable at `bdce0725` and is copied in `pass-1/INVENTORY.md`, section "The NOTE comments". The property to check: `git diff --quiet 4176a037 -- src/substrate/topology/definition.py src/substrate/topology/registration.py` returns 0.

## prerequisites

- 006

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/definition.py`
- `src/substrate/topology/registration.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- No line other than the NOTE text and the blank lines around it changes.
- `process/signals/current.json` is not modified.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py` — run `git checkout 4176a037 -- src/substrate/topology/definition.py`. This removes lines 52–55 (the string that opens `NOTE: The idea of a Fragment is completely uneccessary.`) and lines 72–76 (the string that opens `NOTE: here we see that the Topology is still not expressed as simply as possible.`).
- `src/substrate/topology/registration.py` — run `git checkout 4176a037 -- src/substrate/topology/registration.py`. This removes lines 9–15 of the docstring (the paragraph that opens `NOTE: this is a design with too much indirection.`).

### Content assertions

- `git diff --quiet 4176a037 -- src/substrate/topology/definition.py src/substrate/topology/registration.py` returns 0.
- `grep -c "NOTE:" src/substrate/topology/definition.py src/substrate/topology/registration.py` prints `0` for both files.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/kernel/test_to_registration.py tests/topology/test_builder_equivalence.py -q` returns 0
- `ruff check src/substrate/topology/definition.py src/substrate/topology/registration.py` returns 0
- `ruff format --check src/substrate/topology/definition.py src/substrate/topology/registration.py` returns 0
- `python scripts/strip_comments.py --check src/substrate/topology/definition.py src/substrate/topology/registration.py` returns 0
- `mypy` returns 0
- `lint-imports` returns 0
- `ruff check .` returns 1 and `ruff format --check .` returns 1 until sprint 009 closes, because four files still hold NOTE strings. They are graded at sprint 009.

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

Both files are byte-identical to their `4176a037` content and the named tests pass.

## notes

`4176a037` is the parent of `bdce0725`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files modified, one concept.

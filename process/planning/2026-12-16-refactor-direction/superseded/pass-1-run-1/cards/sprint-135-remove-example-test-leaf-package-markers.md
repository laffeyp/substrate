# Sprint 135 — `tests/examples/code_evolution/` and `tests/examples/conversation/` stop being packages

```yaml
---
id: 135
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `0aaa53d0`. No card before this one changes either file.

## scope

Remove `tests/examples/code_evolution/__init__.py` and `tests/examples/conversation/__init__.py`, two files that hold only the two-line licence header. The property to check: neither file exists and every test module in the two folders is still collected.

## prerequisites

- none. Deck order: this card runs after 134 and before 136, which removes the parent marker `tests/examples/__init__.py`.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/code_evolution/__init__.py` (2 lines)
- `tests/examples/conversation/__init__.py` (2 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No test module or test function changes. No file other than the two removed changes.
- The number of tests collected from the two folders is the same before and after the card.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/code_evolution/__init__.py` (removed)
- `tests/examples/conversation/__init__.py` (removed)

### Steps

1. Before the change, run `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/code_evolution tests/examples/conversation --collect-only -q` and note the count on its last line.
2. `git rm tests/examples/code_evolution/__init__.py tests/examples/conversation/__init__.py`.
3. Run the same command again. The count must equal the one noted in step 1.

### Content assertions

- `test ! -e tests/examples/code_evolution/__init__.py && test ! -e tests/examples/conversation/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/code_evolution tests/examples/conversation --collect-only -q` returns 0, and its count equals the count step 1 noted.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/code_evolution tests/examples/conversation -q -m "not realmodel and not swebench_harness"`

The card removes two files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports the same passed and skipped counts as before the card.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The two header-only `__init__.py` files are gone, the two folders' tests are collected and pass as before, and every command above returns 0.

## notes

- Gap A of the review; deck Settled 15.
- `tests/examples/code_evolution/test_code_evolution_join.py:15` imports `tests.examples.code_evolution_task`, a module one folder up; that path depends on `tests/examples/`, not on this folder, and card 136 covers it. Nothing imports `tests.examples.code_evolution` or `tests.examples.conversation` by name.
- The eight test module base names in the two folders are unique in `tests/` and `research/tests/` (`git ls-files 'tests/*.py' 'research/tests/*.py' | xargs -n1 basename | sort | uniq -d` prints only `__init__.py` and `conftest.py`), so pytest's `prepend` mode imports each by base name without collision.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

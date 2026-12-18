# Sprint 469 — every structure test must pass

---
id: 469
status: pending
phase: 1
pass_kind: architecture
---

## scope

`OPEN_REASON` in `tests/test_structure.py` marks every structure test as an expected failure while pass 1 is open. With the reason empty, the constant and the `pytestmark` line that reads it do nothing, so both go. The checkable property: the file holds no expected-failure mark, and every test in it passes without `--runxfail`.

## prerequisites

- 001–468; this is the last card that changes substrate (470–473 change substrate-ui)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tooling, as installed"
- `tests/test_structure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test of the file is removed, skipped or weakened
- no line changes except the two blocks below

## artifact contract

### Files created

- none

### Files modified

- `tests/test_structure.py`

### Edits

**1.** Before the change, this returns 0. If it does not, a module does not meet the form and the card stops:

```sh
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail
```

**2.** Lines 27–33, old:

```python
    }
)
OPEN_REASON = (
    "pass 1 of the refactor is open; a card runs this file with --runxfail -k on what it finishes"
)

PACKAGE_DIR = ROOT / "src" / PACKAGE
```

New:

```python
    }
)

PACKAGE_DIR = ROOT / "src" / PACKAGE
```

**3.** Lines 40–45, old:

```python
)

pytestmark = [pytest.mark.xfail(reason=OPEN_REASON, strict=False)] if OPEN_REASON else []


def _relative(path: Path) -> str:
```

New:

```python
)


def _relative(path: Path) -> str:
```

### Content assertions

- `sh -c '! grep -nE "OPEN_REASON|pytestmark|xfail|skip" tests/test_structure.py'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check tests/test_structure.py`
- `RUN ruff format --check tests/test_structure.py`
- `RUN pytest tests/test_structure.py`
- `sh -c '! uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -q | grep -E "xfailed|xpassed|skipped|failed"'`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Every structure test passes as an ordinary test, in the commit hook and in CI.

## notes

`pytest` stays imported: `test_module_follows_the_rules` uses `pytest.mark.parametrize`. The number of tests in the file follows the number of modules in the package, so the card states none.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

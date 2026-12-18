# Sprint 161 — the two empty `per-turn.md` files go

---
id: 161
status: pending
phase: 1
pass_kind: architecture
---

## scope

Remove the two zero-byte `per-turn.md` files of the example bundles, and change the one test line that requires them. The property to check: no file under `src/substrate/examples` is empty.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "`py.typed`", last paragraph
- `tests/test_installed_public_examples.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `src/substrate/examples/manifests/code_review.bundle/per-turn.md` holds 51 bytes and stays; the test still requires it.

## artifact contract

### Files created

- none

### Files removed

- `src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md` (0 bytes), with `git rm`
- `src/substrate/examples/manifests/research_sweep.bundle/per-turn.md` (0 bytes), with `git rm`

### Files modified

- `tests/test_installed_public_examples.py`, line 78. Old:

```python
    assert bundle.joinpath("per-turn.md").is_file(), name
```

New:

```python
    assert bundle.joinpath("per-turn.md").is_file() == (name == "code_review"), name
```

### Content assertions

- `test -s src/substrate/examples/manifests/code_review.bundle/per-turn.md`
- `sh -c "test -z \"$(find src/substrate/examples -type f -size 0 -not -path '*/__pycache__/*')\""`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_installed_public_examples.py` returns 0

## done criteria

Only the bundle that has per-turn text has a `per-turn.md`, and the installed-wheel test says so.

## notes

- Three paths change, not two: the form requires the two removals and the test in the same card.
- The test line names the removed files, so it changes here. It still requires `code_review`'s file, and now requires the other two to be absent.
- substrate-ui reads a bundle's slots through `_read_prose_slot` (`topologies/session/prompt_assembly/guidance_bundles/bundles.py`), which returns `""` for a missing file, the same text an empty file gives.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] One concept; three paths, as the form requires.

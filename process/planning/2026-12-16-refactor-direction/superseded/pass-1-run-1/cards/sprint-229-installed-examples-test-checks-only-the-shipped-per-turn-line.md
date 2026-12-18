# Sprint 229 — the installed-examples test checks only the per-turn line that ships

```yaml
---
id: 229
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: change (a test, ahead of the remove in 230). Written against substrate `fbddbee4`. No card before this one changes `tests/test_installed_public_examples.py`.

## scope

In `tests/test_installed_public_examples.py`, replace line 78 of the probe, which requires every example bundle to ship a `per-turn.md`, with a check that `code_review`'s `per-turn.md` ships and is not empty. The other two bundles' `per-turn.md` files are zero bytes and card 230 removes them. The property to check: the test passes with the two empty files present (now) and absent (after 230).

## prerequisites

- none. Deck order: first card of `DECK-chunk-2-examples-a.md`; 230 needs it.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/test_installed_public_examples.py` (205 lines)
- `src/substrate/examples/manifests/code_review.bundle/per-turn.md` (1 line; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No line of the test other than line 78 changes; the probe's other checks of the three bundles (manifest name, `bundle.toml` name, non-empty `methodology.md` and `style.md`, non-empty template) stay.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_installed_public_examples.py`

### Steps

1. In `tests/test_installed_public_examples.py`, replace line 78 (inside the `_PROBE` string, in the loop `for name in ("best_of_n_verified", "code_review", "research_sweep"):`, indented four spaces).

   Old:

```python
    assert bundle.joinpath("per-turn.md").is_file(), name
```

   New (two lines, indented four and eight spaces):

```python
    if name == "code_review":
        assert bundle.joinpath("per-turn.md").read_text(encoding="utf-8").strip(), name
```

   The file becomes 206 lines; line 78 is the `if`, line 79 the `assert`, line 80 `    assert template.read_text(encoding="utf-8").strip()`.

### Content assertions

- `sed -n 78p tests/test_installed_public_examples.py` prints `    if name == "code_review":`.
- `sed -n 79p tests/test_installed_public_examples.py` prints `        assert bundle.joinpath("per-turn.md").read_text(encoding="utf-8").strip(), name`.
- `sh -c "! grep -q 'joinpath(\"per-turn.md\").is_file()' tests/test_installed_public_examples.py"` returns 0.
- `test "$(wc -l < tests/test_installed_public_examples.py | tr -d ' ')" = 206` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_installed_public_examples.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_installed_public_examples.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

No `mypy` command: the file is under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `1 passed`, as at `fbddbee4`. It builds the wheel offline and takes up to three minutes (the test's own timeout is 180 s).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The probe no longer requires the two empty `per-turn.md` files, still requires `code_review`'s non-empty one, and every command above returns 0.

## notes

- Plan, pass 1, "Other zero-byte files": "`tests/test_installed_public_examples.py` requires every bundle's `per-turn.md` to exist, and changes with the card that removes them." The change cannot sit in 230 itself: 230 removes two files, and a third file breaks the two-file limit (C3). This card runs first, and its check holds before and after 230.
- Checklist C12: no test is removed. The test function stays; the dropped checks name exactly `best_of_n_verified.bundle/per-turn.md` and `research_sweep.bundle/per-turn.md`, the two paths 230 removes.
- A missing `per-turn.md` and an empty one load the same: substrate-ui's `_read_prose_slot` (`topologies/session/prompt_assembly/guidance_bundles/bundles.py:104-129`, at substrate-ui `ca6087b5`) returns `""` when no slot file or folder exists, and `"".rstrip("\n")` for an empty file.
- The edited lines are inside a string that the probe runs with `python -I -c`; `ruff` does not parse them, so the probe run is the check.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

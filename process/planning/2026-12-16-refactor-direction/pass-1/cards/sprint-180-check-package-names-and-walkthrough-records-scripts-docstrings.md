# Sprint 180 — the package-name check and walkthrough-record scripts open with one plain sentence

```yaml
---
id: 180
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file (card 049 names `scripts/check_package_names.py` in its notes as a chunk-close gate and does not change it).

## scope

Replace the module docstrings of `scripts/check_package_names.py` (which cites "Plan section 7" and names `docs/contract_types/index.md`, a page of import-linter's documentation, not of this repository) and `scripts/gen_walkthrough_records.py` (which names `examples/tests/spec_references/test_reference_topologies.py`, a path that does not exist, and cites "D-8") with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, and `scripts/check_package_names.py` still exits 0.

## prerequisites

- none (deck order: after 179)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `scripts/check_package_names.py` (99 lines; no license header, the docstring is lines 1–14)
- `scripts/gen_walkthrough_records.py` (83 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of `scripts/gen_walkthrough_records.py`, the license header, are not changed. `scripts/check_package_names.py` has no license header, and this card does not add one. Neither file has a NOTE comment.
- Only the docstring lines below change. No file other than the two named below changes, and no walkthrough record is regenerated.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_package_names.py`
- `scripts/gen_walkthrough_records.py`

### Steps

1. In `scripts/check_package_names.py`, replace lines 1–14.

   Old:

```python
"""Plan section 7: nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

import-linter cannot say this: its wildcards replace a whole module name, and `foo*` is not a
valid expression (import-linter 2.11, docs/contract_types/index.md, "Wildcards"). So the rule is
this script, which parses every tracked .py file under src/substrate (listed by `git ls-files`,
read from the index with `git show :<path>`, never from the working tree) and reports each import
whose dotted name has a part containing one of the names.
`from pkg import name` counts as an import of `pkg.name` when `pkg.name` is a tracked module.

BASELINE holds the imports that exist today; it is empty. An entry that no longer matches an
import fails the check, so the baseline can only shrink.

Usage: check_package_names.py   (exit 1 and print file:line for each import not in the baseline)
"""
```

   New:

```python
"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui."""
```

   The file is then 86 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `scripts/gen_walkthrough_records.py`, replace lines 3–14.

   Old:

```python
"""Generate the committed CI-mode run records for R-1/R-2/R-3 under docs/walkthroughs/records/.

These records are DETERMINISTIC (deterministic stand-in Producers, no network) and small, so
they can be committed and read back from a fresh checkout — they ARE the durable, replayable
artifact the product is about. `docs/walkthroughs/README.md` points `substrate tail` / `inspect`
/ `replay` at them. Regenerate with `uv run python scripts/gen_walkthrough_records.py` after a
reference-topology change that alters the recorded event shape.

Note: each record's wall-clock `t` field varies per generation (it is excluded from D-8
log-equivalence); the EVENT SEQUENCE is what is stable and asserted by
examples/tests/spec_references/test_reference_topologies.py.
"""
```

   New:

```python
"""Writes the deterministic run records of the three reference walkthroughs."""
```

   The file is then 72 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 1p scripts/check_package_names.py` prints `"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui."""`.
- `sed -n 3p scripts/gen_walkthrough_records.py` prints `"""Writes the deterministic run records of the three reference walkthroughs."""`.
- `test "$(wc -l < scripts/check_package_names.py)" -eq 86 && test "$(wc -l < scripts/gen_walkthrough_records.py)" -eq 72` returns 0.
- `sh -c "! grep -qE 'Plan section|docs/contract_types|examples/tests/spec_references|D-8' scripts/check_package_names.py scripts/gen_walkthrough_records.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; ast.parse(open('scripts/gen_walkthrough_records.py').read())"` returns 0.
- `head -1 scripts/gen_walkthrough_records.py | grep -c SPDX` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check scripts/check_package_names.py scripts/gen_walkthrough_records.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/check_package_names.py scripts/gen_walkthrough_records.py`
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py`

No test imports either script (`git grep -lE 'check_package_names|gen_walkthrough_records' -- tests research/tests` prints nothing at `76feb96b`). `check_package_names.py` is run itself; it reads the git index only and exits 0 at `76feb96b`. `gen_walkthrough_records.py` is not run, because it deletes and rewrites `docs/walkthroughs/records`; the `ast.parse` assertion stands for it. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- `python scripts/check_package_names.py` prints nothing and exits 0, as before the card.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 53 and 54 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The old docstring of `check_package_names.py` explained why the rule is a script and not an import-linter contract; that reason belongs in the commit message (working agreement), not the module description.
- The test of the walkthrough records is `tests/examples/spec_references/test_reference_topologies.py`; the sentence names no path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.

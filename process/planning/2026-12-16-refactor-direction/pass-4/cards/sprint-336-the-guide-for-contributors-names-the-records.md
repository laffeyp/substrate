---
id: 336
status: pending
phase: 4
pass_kind: docs
---

# Sprint 336 — the guide for contributors names the records of the examples

## scope

`CONTRIBUTING.md` names the committed records of the examples and the script that writes them, in the place of the old walkthrough records, and links to round 7 of the runbook.

## prerequisites

- 333 (the script in its last form)
- 334 (creates round 7 of the runbook)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `CONTRIBUTING.md`
- `scripts/gen_topology_records.py`, as card 333 leaves it

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The gates and the deferrals do not change.

## artifact contract

### Files created

- none

### Files modified

- `CONTRIBUTING.md`

### Edits

Line numbers are those of the file at `2a33cd0b`. Each old text is a part of its line.

**`CONTRIBUTING.md`**, line 24. Old:

```markdown
`RUNBOOK-2026-12-18-substrate-r6.md`
```

New:

```markdown
`RUNBOOK-2026-12-19-substrate-r7.md`
```

**`CONTRIBUTING.md`**, line 53. Old:

```markdown
The committed walkthrough run records at `docs/walkthroughs/records/` regenerate with `uv run python scripts/gen_walkthrough_records.py`.
```

New:

```markdown
Each example has its committed run records in `examples/<name>/records/`. `uv run python scripts/gen_topology_records.py examples.<name>` writes them again, and `uv run python scripts/diff_regenerated_records.py` proves that fresh runs still match the committed records of every example, of `code_review` and of `swebench_repair`. The records in `tests/fixtures/records/` are written by `scripts/gen_fixture_records.py`.
```

### Content assertions

- `sh -c '! grep -nE "walkthroughs/records|gen_walkthrough|substrate-r6" CONTRIBUTING.md'`
- `sh -c 'test -f RUNBOOK-2026-12-19-substrate-r7.md && test -f scripts/gen_topology_records.py && test -f scripts/diff_regenerated_records.py && test -f scripts/gen_fixture_records.py && test -d tests/fixtures/records'`

### Command exit codes

- `git diff --check -- CONTRIBUTING.md` returns 0

## observation contract

None; documentation.

## rules

- 12: one script writes the records of every example.

## done criteria

The page names only files that exist when the pass closes.

## notes

Card 262 waits for this card: it removes the old records and their script.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

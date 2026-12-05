# Sprint 523 — stage 13 code style: strip history-only comments (sprint/ticket pointers)

```yaml
---
id: 523
status: pending
phase: substrate-refactor-record (sequence stage 13 — code style)
pass_kind: architecture
depends_on: [522]
plan: SEQUENCE :253-261 ("Aliases, in-repository compatibility code and history in comments are removed"); design r4 §"Code style" §"History in comments" (250 sprint/ticket comments, 187 § marks, ~550 history-citing docstrings)
cross_repo: substrate only
hard_rule_6_exception: YES — one mechanical sweep across many files; one concept (strip the history pointers that git and BLACKBOARD already hold); logged.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Design r4 §"Code style" / §"History in comments": "250 comments name a `Sprint N` or `Knnn` ticket, and comments hold 187 `§` marks. Counting docstrings as well, there are about 550 and 480. ... A reader of `runtime.py` gets the case history before the behaviour. A comment keeps a requirement reference only where the line implements a contract, such as the rule that an invalid emission is recorded and numbered, and says why when the reason is not visible. **Sprint and review history stays in git and `BLACKBOARD.md`**, where it already is."

Strip history-only comment lines whose entire content is a sprint/ticket pointer. Keep comments that carry a design reason, a non-obvious invariant, or a published-spec citation.

**Delete the comment when the WHOLE line reads only as history:**

Exact patterns that are always history-only (delete the entire `# …` line, preserve leading indent, do not merge surrounding lines):
- `# Sprint NNN:` followed only by narrative such as `"...deleted"`, `"...renamed"`, `"...added"`, `"...restored"`, or an issue reference. Example: `# Sprint 065: ... deleted` → remove the whole line.
- `# UI sprint NNN:` + narrative.
- `# K<digits>:` or `# K<digits> —` when the rest is narrative. Example: `# K277 — preparatory change for K278` → remove.
- `# F<digits>:` when it labels a lens-audit finding without explaining the invariant. Example: `# F025 fix (review 2026-08-08)` → remove.
- `# review NNNN-NN-NN` / `# review R<digits>` when the whole line is just the review pointer.
- `# BLACKBOARD 2026-NN-NN:` when the whole line names the entry without its reasoning.

**KEEP the comment** (do not touch):
- Any comment whose text names an invariant (`# must be called before X`, `# the Bus holds exactly one writer`), a safety note (`# render-thread safe`), a platform fact (`# Darwin's fsync does not guarantee ...`), or a published-spec citation (`# tech spec §16.4`, `# F-API-6`, `# RFC 8785 §3.2`).
- A comment that starts with a sprint pointer AND continues with design content: trim ONLY the sprint prefix, preserve the design content. Example: `# Sprint 268: prevent the Writer from holding a lock while flushing — the record writer must not block the cycle; that rule holds under all backends` → keep the comment, strip the leading `Sprint 268: ` so the design reason stands alone.
- Docstrings that cite sprint context inline with design reasoning — preserve. Docstrings that are purely historical (one line saying "Sprint 311 renamed this") — remove the whole docstring line and leave the function docstring empty if nothing else remains.

**Mechanical rule, applied conservatively:**

- A comment line whose ONLY content after `# ` matches `^(UI )?[Ss]print \d+:` or `^K\d+( [-—]|:)` or `^F\d+ fix` or `^review \d{4}-\d{2}-\d{2}` with no other technical content — DELETE.
- When unsure whether a comment carries a design reason, KEEP it. Err toward keeping; the next card can cull further.

**Also delete:**
- `_TRIGGER_FIRED = TRIGGER_FIRED` aliases inside a single file (both names defined there, no other consumer). Live-grep for `^(_[A-Z_]+) = ([A-Z_]+)$` in `src/substrate/` and check whether the right-hand name is defined in the same file; if so and the `_` alias has no external consumer, DELETE both the assignment and all uses, replacing every use of `_NAME` with `NAME`.
- `import os as _os` style when `os` is already plainly imported in the same file.
- `has_<X> = True` immediately followed by `if has_<X>:` — delete both the assignment and unwrap the conditional.

**Also convert:**
- Source-text test assertions like `"except BaseException" not in src` — identify them with `grep -rnE '"except|not in src|read_text()|count\(' tests/` and convert the behaviour-asserting ones to proper tests. Rules of substitution are case-by-case; if a test only asserts a source-text invariant with no viable behaviour test, move it to a new import-linter contract (add to `pyproject.toml`) or leave it alone and record in your supervisor report.

**DO NOT TOUCH:**
- `process/BLACKBOARD.md`, `process/KIT_DIARY.md`, any file under `process/` or `docs/` or `../sdd-kit-3/` — stage 13 is source-tree cleanup; records stay.
- `tests/golden/*/events-*.jsonl` — record fixtures; data, not code.
- Comments inside generated files (`docs/api.md`, `web/vm/signals/*.json` on substrate-ui) — not source.
- Any comment that a careful reader would recognize as a design note, even if sprint-numbered.

## Invariant

After your changes:
- `grep -rnE '^\s*#\s+(UI )?[Ss]print \d+:' src/` reports materially fewer matches than before — the pure-history comments gone. (Don't commit to a specific count; report the before/after numbers.)
- `grep -rnE '^\s*_[A-Z_]+ = [A-Z_]+$' src/substrate/` finds no obvious intra-file aliases (any that remain have cross-file callers).
- `lint-imports` passes with 3 kept, 0 broken.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

- `python -m pytest tests/record/test_golden_master_18_360.py -q` — golden master byte-identical.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

## Done

Pure-history sprint/ticket comments and the two kinds of dead-alias patterns are gone; no behaviour changed; all gates green.

## Notes

- Err toward KEEPING a comment. A false delete removes a design note; a false keep leaves clutter the next card can cull.
- Commit exactly once with message `code style: strip history-only comments and single-file aliases (sprint 523, stage 13)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If the deletions exceed ~300 lines across the tree, that's expected (r4 §Code style estimates 250 sprint-number comments + 187 § marks + hundreds of docstring lines). Normal.
- Hand-author log in `process/WORKING_AGREEMENT.md` gains one line naming this card.

## Supervisor report shape

One paragraph: commit SHA; the before/after count of `# Sprint NNN:` comments across `src/`; the gate tally; the exact count of files touched; the categories of lines removed (sprint-number comments / aliases / dead-conditional vars).

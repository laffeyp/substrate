---
id: 968
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 968 — a test passes over no warning nobody gives

*Committed in substrate-ui.*

## scope

Twelve test files set a filter for a warning whose text begins `session_topology(record_root=None)`. No code gives that warning. The filters go.

## prerequisites

- 453 (its command may have written the old name in the filter as `SessionTopology`)
- 941–957 (the places of the files)
- 965 (changes three of the files)

## context_files

- `../standards/python-form.md`, rule 11
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-session-forms.md`, "Cross-package"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A file whose `pytestmark` holds another mark keeps that one.
- `pytest.ini` does not change.

## artifact contract

### Files created

- none

### Files modified

- by the command: `test_delegate_child_session.py`, `test_seed_alone_exceeds.py`, `test_run_report_git_failure.py`, `test_session_topology_failure_modes.py`, `test_session_topology_refuses_all_completed.py`, `test_session_topology_scripted_turns.py`, `test_session_topology_three_turns.py`, `test_build.py`, `test_callers_hold.py`, `test_review.py`, `test_run_session.py` and `test_run_table_ownership.py`, under `tests/topologies/session/`

### Edits

Run from the root of the repository, in one `bash` shell:

```
FILTERED=$(mktemp)
git grep -lzE 'filterwarnings\(r"ignore:(session_topology|SessionTopology)\\\(record_root=None' -- 'tests/*.py' > "$FILTERED"
test "$(tr -cd '\0' < "$FILTERED" | wc -c)" -eq 12
xargs -0 perl -0777 -pi -e 's/^pytestmark = pytest\.mark\.filterwarnings\(\s*r"ignore:(?:session_topology|SessionTopology)\\\(record_root=None\\\)"\s*\)\n+//m' < "$FILTERED"
xargs -0 uv run --project . ruff check --select F401 --fix --quiet < "$FILTERED"
xargs -0 uv run --project . ruff format < "$FILTERED"
rm "$FILTERED"
```

### Content assertions

- `sh -c '! git grep -n "record_root=None" -- "tests/*.py" | grep filterwarnings'`
- No code gives the warning: `sh -c '! git grep -nE "warn\(" -- topologies backend ../substrate/src 2>/dev/null | grep "record_root=None"'`
- `test "$(git diff HEAD --name-only | wc -l)" -eq 12`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `sh -c 'git diff HEAD --name-only -z -- tests | xargs -0 uv run --project . python -m pytest -k "not real_model" -W "error:session_topology(record_root=None)" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. The last command runs the twelve files with that warning made an error, and none is raised.

## rules

- 11: a filter for what never comes is code nobody uses.

## done criteria

No test names a warning the code does not give.

## notes

`git grep -n "warnings.warn"` at `c8944615` finds one in the app, in `sessions.py`, about a store that cannot be scanned, and none in `src/` of substrate.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One line, gone from twelve files: one concept.

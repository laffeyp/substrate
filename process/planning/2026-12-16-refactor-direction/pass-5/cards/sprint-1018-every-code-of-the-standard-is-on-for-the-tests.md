---
id: 1018
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1018 — every code of the standard is on for the tests

*Committed in substrate-ui.*

## scope

The line `tests/**` of `ruff.toml` no longer sets aside `S110`, `BLE001`, `N806`, `ANN401` and `SLF001`. What is left in it are the five codes a test breaks by design. A finding that lasts stands on its line, with its code and its reason.

## prerequisites

- 973 (leaves the line as it is quoted here)
- 986–1006 (mend the tests of the server, the command line and the scripts)
- 1011–1017 (mend the tests of the session)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-topology.md`, "Findings that last"
- `ruff.toml`, as card 973 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `INP001`, `S101`, `S102`, `S108` and `S310` stay set aside for `tests/**`.
- No line of Python that runs changes, and no other line of `ruff.toml`.

## artifact contract

### Files created

- none

### Files modified

- `ruff.toml`
- by a command: the four tests of step 1, a comment each

### Edits

1. Four lines catch every error in a thread and have a `noqa` without its reason: `tests/support/run_windows.py`, `tests/topologies/session/turn_execution/test_dispatcher.py`, `test_turn_moments.py` beside it, and `tests/backend/sessions/test_server_session_sse.py`. Each hands the error to the test, which asserts on it:

```
BARE=$(mktemp)
git grep -lzE 'except BaseException as exc:  # noqa: BLE001$' -- 'tests/*.py' > "$BARE"
test "$(tr -cd '\0' < "$BARE" | wc -c)" -eq 4
xargs -0 perl -pi -e 's/(except BaseException as exc:  # noqa: BLE001)$/$1 — a thread: the test asserts on it/' < "$BARE"
rm "$BARE"
```

2. **`ruff.toml`**, the line of the tests, with the comment above it. Old:

```toml
# Tests assert, run text they write, name scratch paths and open local URLs by design. The codes from
# S110 on name findings that are still there, until the cards of the tests mend them.
"tests/**" = [
  "INP001", "S101", "S102", "S108", "S310",
  "S110", "BLE001", "N806", "ANN401", "SLF001",
]
```

New:

```toml
# Tests assert, run text they write, name scratch paths and open local URLs by design.
"tests/**" = ["INP001", "S101", "S102", "S108", "S310"]
```

### Content assertions

- The five are on for a test, and those a test breaks by design are off:

```
uv run --project . python -c '
import subprocess, sys
text = "\"\"\"Says.\"\"\"\n\nfrom typing import Any\n\n\ndef read(value: Any) -> None:\n    Name = value._inside\n    try:\n        assert Name\n    except Exception:\n        pass\n"
run = subprocess.run([sys.executable, "-m", "ruff", "check", "--output-format", "concise", "--stdin-filename", "tests/backend/test_probe.py", "-"], input=text, capture_output=True, text=True)
found = {code for code in ("S110", "BLE001", "N806", "ANN401", "SLF001", "S101", "INP001") if code in run.stdout}
assert found == {"S110", "BLE001", "N806", "ANN401", "SLF001"}, run.stdout
'
```

- Every `noqa` in the tests for one of the five gives a reason after its code:

```
sh -c '! git grep -nE "noqa: [A-Z0-9, ]*(S110|BLE001|N806|ANN401|SLF001)[A-Z0-9, ]*$" -- "tests/*.py"'
```

- `test "$(git diff HEAD --name-only | wc -l)" -eq 5`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uvx pre-commit@4.7.0 run ruff-check --all-files` returns 0

## observation contract

None; the card changes no behavior. The commit hook and CI run `ruff check`, so both hold every code of the standard in the tests from this commit on.

## rules

- The standard's "Tooling": a code still off for a folder is named there, and the card that mends the folder's last file takes it out.
- The plan's gate: every code of the standard is on, with no ignore by tree left for rules 11 to 21.

## done criteria

A new finding of any code of rules 11 to 21 in a test fails the commit hook.

## notes

If `ruff check .` names a file of `tests/`, an earlier card left a finding. The builder stops there, as checklist E4 says, and adds no ignore.

If the second assertion names a line, an earlier card wrote a `noqa` without a reason. The builder stops there too, and names the line.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One line of `ruff.toml`, and the four reasons it asks for: one concept.

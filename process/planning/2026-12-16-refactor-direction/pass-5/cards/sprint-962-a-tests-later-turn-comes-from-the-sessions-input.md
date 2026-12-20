---
id: 962
status: pending
phase: 5
pass_kind: functional
---

# Sprint 962 — a test's later turn comes from the session's input

*Committed in substrate-ui.*

## scope

A test that resumes a session does it as the app does since card 447, with `Runtime.resume_with(topology, Initial(SESSION_INPUT, event))`. No test calls the deprecated `Runtime.resume(topology, resume_event=event)`.

## prerequisites

- 443, 447 (the session has its input Producer, and the app resumes through it)
- 446, 887 (the two scripted sessions hold the session's Producers)
- 941–957 (the places of the files)
- 961 (the imports stand at the top)
- 1003, which is built before 961 (writes `tests/scripts/installed_substrate_probe.py`, whose imports stand below code and carry `# noqa: E402`)

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `../substrate/src/substrate/topology/runtime.py`, `resume` and `resume_with`
- `topologies/session/session_inputs/input_producer.py`
- `tests/scripts/test_parked_session_resumes.py`
- `tests/topologies/session/test_settings_change.py`, `tests/topologies/session/language_analysis/test_language_producer.py`

## signal contract

### Emits

- none; no tag of the trace changes. In the records the tests write, a later `UserMessage` comes from `session_input`, with the `TriggerFired`, `ProducerStarted` and `ProducerCompleted` of that Producer around it

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its assertions, but for the one of step 3.
- `resume_event=` of the app's own `TurnDispatcher.turn_sync` stays. It is no form of substrate's.
- `parked_session.record` and the committed CI records are not written again.

## artifact contract

### Files created

- none

### Files modified

- by the program: the 33 files of the deck, S3, with 48 calls at `c8944615`. The call of `test_installed_substrate_boundary.py` is in `installed_substrate_probe.py` when this card runs
- by hand: `tests/scripts/test_parked_session_resumes.py`, one assertion
- written again by their command, step 4: `tests/fixtures/characterization/language_producer.frames.json` and `settings_change.frames.json`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-962.txt"
test -s "${TMPDIR:-/tmp}/tests-before-962.txt"
```

2. The calls and their imports. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

INPUT = "from topologies.session.session_inputs.input_producer import SESSION_INPUT"
MARK = b"  # noqa: E402"


def is_old_resume(node):
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "resume"
        and any(keyword.arg == "resume_event" for keyword in node.keywords)
    )


def positions(lines):
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    return starts


def marked_as(node, lines, text):
    is_marked = any(MARK.strip() in line for line in lines[node.lineno - 1 : node.end_lineno])
    return text.encode() + (MARK if is_marked else b"") + b"\n"


def rewritten(source):
    tree, lines = ast.parse(source), source.splitlines(keepends=True)
    starts = positions(lines)
    changes = []
    for call in filter(is_old_resume, ast.walk(tree)):
        end = starts[call.func.end_lineno - 1] + call.func.end_col_offset
        changes.append((end, end, b"_with"))
        (event,) = [keyword for keyword in call.keywords if keyword.arg == "resume_event"]
        start = starts[event.lineno - 1] + event.col_offset
        value = starts[event.value.lineno - 1] + event.value.col_offset
        end = starts[event.value.end_lineno - 1] + event.value.end_col_offset
        changes.append((start, value, b"Initial(SESSION_INPUT, "))
        changes.append((end, end, b")"))
    if not changes:
        return source
    imports = [node for node in tree.body if isinstance(node, ast.ImportFrom)]
    names = {alias.name for node in imports for alias in node.names}
    (kernel, *_) = [node for node in imports if node.module == "substrate"]
    if "Initial" not in names:
        kept = [ast.unparse(alias) for alias in kernel.names]
        line = f"from substrate import {', '.join(sorted([*kept, 'Initial']))}"
        start, end = starts[kernel.lineno - 1], starts[kernel.end_lineno]
        changes.append((start, end, marked_as(kernel, lines, line)))
    if "SESSION_INPUT" not in names:
        (*_, session) = [node for node in imports if (node.module or "").startswith("topologies.")]
        end = starts[session.end_lineno]
        changes.append((end, end, marked_as(session, lines, INPUT)))
    for start, end, new in sorted(changes, reverse=True):
        source = source[:start] + new + source[end:]
    return source


found = subprocess.run(
    ["git", "grep", "-l", "resume_event=", "--", "tests/*.py"],
    capture_output=True,
    text=True,
    check=True,
)
changed = 0
for path in map(Path, found.stdout.splitlines()):
    old = path.read_bytes()
    new = rewritten(old)
    if new != old:
        path.write_bytes(new)
        changed += 1
print(changed, "files")
PY
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

3. **`tests/scripts/test_parked_session_resumes.py`**. Old:

```python
    assert um["producer"] is None
```

New:

```python
    assert um["producer"]["kind"] == SessionProducerKind.SESSION_INPUT
```

Below its import of `SESSION_INPUT`, a new line:

```python
from topologies.session.session_vocabulary.kinds import SessionProducerKind
```

4. The two pinned streams whose session has a later turn:

```
SUBSTRATE_REGENERATE_FIXTURES=1 uv run --project . python -m pytest -q -p no:cacheprovider \
  tests/topologies/session/test_settings_change.py::test_settings_change_frame_stream_is_pinned \
  tests/topologies/session/language_analysis/test_language_producer.py::test_language_frame_stream_is_pinned
```

### Content assertions

- **No test uses the old form:**

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
left = [
    f"{path}:{node.lineno}"
    for path in files.stdout.splitlines()
    for node in ast.walk(ast.parse(Path(path).read_text(encoding="utf-8")))
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "resume"
]
assert left == [], left
PY
```

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-962.txt" -'
```

- Each of the two streams holds what it held, and the input Producer's events beside it. This runs before the commit:

```
before=$(mktemp -d)
git archive HEAD tests/fixtures/characterization | tar -x -C "$before"
uv run --project . python - "$before" <<'PY'
import json
import sys
from collections import Counter
from pathlib import Path

FOLDER = Path("tests/fixtures/characterization")


def kinds(path):
    return Counter(event["kind"] for event in json.loads(path.read_text(encoding="utf-8")))


for name in ("language_producer.frames.json", "settings_change.frames.json"):
    old, new = kinds(Path(sys.argv[1]) / FOLDER / name), kinds(FOLDER / name)
    assert old - new == Counter(), (name, old - new)
    added = set(new - old)
    assert added == {"substrate.TriggerFired", "substrate.ProducerStarted", "substrate.ProducerCompleted"}, (name, added)
PY
```

- `test "$(git diff HEAD --name-only -- tests/fixtures | grep -vc '\.py$')" -eq 2`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/command_line -k "not real_model" -q -p no:cacheprovider'` returns 0
- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly tests/topologies/session/views tests/scripts/test_installed_substrate_boundary.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

`test_a_resume_writes_no_second_first_message` resumes a session and reads both messages off the record. `test_parked_session_resumes.py` resumes the record an earlier version wrote, and finds the new message with `session_input` as its Producer.

## rules

- 12: one way to resume a session, the one the app uses.
- 21: a test sends a session what its caller sends.

## done criteria

No test calls `Runtime.resume`.

## notes

One assertion changes: the parked session's new message had no Producer, and has one now. The form names this change ("Input from outside").

The two streams change by design (C9). `DECK-session-forms.md` said they would when this group moved their tests.

`tests/support/session_turns.py` and `tests/command_line/session_records.py` hold the resume of the tests that use them, and `installed_substrate_probe.py` is started by its test, so the last two commands run those tests too.

An import the program writes carries `# noqa: E402` when the import it replaces or follows carries it. In `installed_substrate_probe.py` the imports stand below the lines that make the path, and `ruff check tests` would refuse one without its mark.

Where a session's event goes to `turn_sync`, the dispatcher makes the `Initial` (card 447).

If a test fails because it counts Producers or Triggers of a later turn, the builder stops there (E4). A search at `c8944615` found none but the one of step 3.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One repeated change, with the one assertion and the two streams it reaches: one concept.

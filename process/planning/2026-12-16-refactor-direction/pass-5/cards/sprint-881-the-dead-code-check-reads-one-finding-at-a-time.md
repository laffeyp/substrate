---
id: 881
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 881 — the dead-code check reads one finding at a time

*Committed in substrate-ui.*

## scope

`check_dead_code.py` reads one finding of knip and one line of vulture in a function each, rewrites its baseline in another, and its description tells no history. What it runs, finds, prints, writes and returns stays.

## prerequisites

- 602, 851, 852 (set what vulture scans)
- 877

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_dead_code.py`, as card 852 leaves it
- `tests/test_check_dead_code.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- knip and vulture get the same commands.
- `--prune` never adds an entry, keeps each note, and writes every finding when there is no baseline.
- `ROOT`, `BASELINE`, `KNIP`, `VULTURE`, `knip_findings`, `vulture_findings`, `current_findings`, `load_baseline`, `write_baseline`, `failures`, `pruned` and `main` keep their names and arguments, which the tests and `fold_entries.py` use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_dead_code.py`

### Edits

1. Its docstring. Old:

```
"""Fail when a dead export, file, dependency or Python name is not one the baseline holds (Sprint
626).
```

New:

```
"""Fail when a dead export, file, dependency or Python name is not one the baseline holds.
```

The last two sentences of the docstring, which begin "`signals_gen.py` is generated", whole. New:

```
`signals_gen.py` is generated and not scanned.
```

2. After the line of `NAMED`, a new one:

```python
KNIP_LABELS = ("file", "owners")
```

3. The functions `_knip_symbol` and `knip_findings`, whole. New:

```python
def _knip_symbol(item: dict | list[dict]) -> str:
    if isinstance(item, list):
        return "|".join(sorted(entry["name"] for entry in item))
    if item.get("namespace"):
        return f"{item['namespace']}.{item['name']}"
    return item["name"]


def _knip_line(item: dict | list[dict]) -> int:
    return 0 if isinstance(item, list) else item.get("line", 0)


def knip_findings() -> dict[Key, int]:
    report = json.loads(_run(KNIP, "knip", {0}))
    return {
        (row["file"], kind, _knip_symbol(item)): _knip_line(item)
        for row in report["issues"]
        for kind, items in row.items()
        if kind not in KNIP_LABELS
        for item in items
    }
```

4. The function `vulture_findings`, whole, with one function before it. New:

```python
def _vulture_finding(text: str) -> tuple[Key, int]:
    parsed = REPORT.match(text)
    if parsed is None:
        sys.exit(f"check_dead_code: unrecognised vulture line: {text!r}")
    path, line, message = parsed["path"], int(parsed["line"]), parsed["message"]
    named = NAMED.match(message)
    if named:
        return (path, named["kind"], named["name"]), line
    return (path, message.split(" after ")[0], _source_line(path, line)), line


def vulture_findings() -> dict[Key, int]:
    return dict(
        _vulture_finding(text) for text in _run(VULTURE, "vulture", VULTURE_OK).splitlines()
    )
```

5. `load_baseline`, whole. New:

```python
def load_baseline() -> dict[Key, str]:
    if not BASELINE.exists():
        return {}
    document = json.loads(BASELINE.read_text(encoding="utf-8"))
    shared = {(e["file"], e["kind"], e["symbol"]): e.get("note", "") for e in document["findings"]}
    return {
        (path, kind, symbol): note
        for (path, kind, symbol), note in merged_keyed("dead_code", shared, parts=3).items()
    }
```

6. `main`, whole, with one function before it. New:

```python
def rewrite_baseline(found: dict[Key, int]) -> None:
    if BASELINE.exists():
        write_baseline(pruned(found, load_baseline()))
    else:
        write_baseline(dict.fromkeys(found, ""))


def main(argv: list[str]) -> int:
    found = current_findings()
    if "--prune" in argv:
        rewrite_baseline(found)
        print(f"check_dead_code: wrote {BASELINE.relative_to(ROOT)}")
    problems = failures(found, load_baseline())
    for problem in problems:
        print(problem)
    return 1 if problems else 0
```

7. The format:

```
uv run --project . ruff format scripts/checks/check_dead_code.py
```

### Content assertions

- `sh -c '! grep -niE "sprint|first run was|of the 539" scripts/checks/check_dead_code.py'`
- The old check and the new one find the same in what the two tools really print, and say and write the same with the baseline as it is, with one entry gone and a made-up one, and without a file. Both tools run once, and both checks read their output:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/checks/check_dead_code.py > "$kept/before_dead_code.py"
cat > "$kept/compare.py" <<"PY"
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path

import before_dead_code
import check_dead_code

run, answers = subprocess.run, {}


def once(command, **options):
    key = tuple(command)
    if key not in answers:
        answers[key] = run(command, **options)
    return answers[key]


subprocess.run = once
root, kept = Path.cwd(), Path(sys.argv[1])
start = (root / "scripts/checks/dead_code_baseline.json").read_text(encoding="utf-8")
changed = json.loads(start)
changed["findings"] = changed["findings"][1:]
changed["findings"].append({"file": "server.py", "kind": "unused function", "symbol": "made_up", "note": "why"})
before_dead_code.ROOT = root
scratch = root / "scripts/checks/probe_baseline.json"


def said(module, text, arguments):
    module.BASELINE = scratch
    scratch.unlink(missing_ok=True)
    if text is not None:
        scratch.write_text(text, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main(arguments)
    return code, out.getvalue(), scratch.read_text(encoding="utf-8") if scratch.exists() else None


codes = []
try:
    for text in (start, json.dumps(changed), None):
        for arguments in ([], ["--prune"]):
            old, new = (said(module, text, arguments) for module in (before_dead_code, check_dead_code))
            assert old == new, (arguments, old[:2], new[:2])
            codes.append(new[0])
finally:
    scratch.unlink(missing_ok=True)
assert len(answers) == 2 and 0 in codes and 1 in codes, (len(answers), codes)
PY
PYTHONPATH="scripts/checks:$kept" uv run --project . python "$kept/compare.py" "$kept"
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python -m pytest tests/test_check_dead_code.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the description says what the check does.
- 12: existing part used: `merged_keyed`.
- 14: a finding is read in one function, and the findings are gathered in another.

## done criteria

The second assertion passes: the old check and the new one agree in all six cases.

## notes

`failures`, `pruned` and `main` look like those of `check_complexity.py`. They are not joined: one compares a number and the other only whether a finding is held, so they change for different reasons (rule 12).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

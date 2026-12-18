# Sprint 470 — substrate-ui's two baselines follow the moved files

---
id: 470
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/baselines/names.json` and `scripts/baselines/private_imports.json` in `../substrate-ui` hold counts by file path, substrate's files included. Rewrite both with their own commands against the finished substrate tree. The checkable property: both checks exit 0, every moved file's count stands under its new path, and no count rises except the two the form causes.

## prerequisites

- 469: every card of substrate is built, committed and checked out on `pass1-run2`

## where this card runs

This card changes files in `../substrate-ui` only and is committed there, on a branch named `pass1-run2` cut from its current HEAD. From the root of the substrate repository:

```sh
cd ../substrate-ui
git status --short
git switch -c pass1-run2
bash scripts/install-local-substrate.sh
```

`git status --short` prints nothing; if it prints a line, stop. Every command below runs in `../substrate-ui`.

**Nothing is committed in substrate-ui between card 011 and this card.** The two checks fail from card 011, the first that moves a file, until this commit, and the commit hook runs both. This is the first commit on the branch.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/scripts/check_names.py`, `../substrate-ui/scripts/check_private_imports.py`, `../substrate-ui/scripts/source_files.py`, `../substrate-ui/scripts/baselines/entries.py`
- `../substrate-ui/scripts/baselines/names.json`, `../substrate-ui/scripts/baselines/private_imports.json`, `../substrate-ui/scripts/baselines/entries/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no file under `scripts/baselines/entries/` changes: its two files name no substrate path, and their `names` counts are the files' own
- no check is loosened

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/scripts/baselines/names.json`
- `../substrate-ui/scripts/baselines/private_imports.json`

### Edits

**1.** Rewrite both files with their own command:

```sh
uv run --project . python scripts/check_names.py --update
uv run --project . python scripts/check_private_imports.py --update
```

**2.** `--update` would also take in a new finding, so compare the result with the old files carried to the new paths. This prints `baselines follow the moves` and exits 0:

```sh
uv run --project . python - <<'PY'
import json
import subprocess

FOLDERS = [
    ("tests/command_line/", "tests/cli/"),
    ("tests/agents/tools/", "tests/tools/"),
    ("tests/agents/tool_loop/", "tests/topologies/tool_loop/"),
    ("tests/agents/patterns/test_coding_", "tests/topologies/coding_flow/test_coding_"),
    ("tests/agents/models/test_command_line_", "tests/models/command_line/test_command_line_"),
    ("tests/agents/models/test_ollama_", "tests/models/ollama/test_ollama_"),
    ("tests/agents/models/", "tests/models/"),
]
FILES = {
    "src/substrate/_support/encoding.py": "src/substrate/encoding.py",
    "src/substrate/bus.py": "src/substrate/bus/bus.py",
    "src/substrate/event.py": "src/substrate/event/event.py",
    "src/substrate/cli/_common.py": "src/substrate/cli/utils.py",
    "tests/kernel/test_event_types.py": "tests/event/test_event_types.py",
    "tests/kernel/test_routes.py": "tests/route/test_routes.py",
    "tests/kernel/test_attach.py": "tests/record/test_attach.py",
    "tests/kernel/test_locking.py": "tests/record/test_locking.py",
    "tests/library/test_composition.py": "tests/producer/test_composition.py",
    "tests/record/test_encoding.py": "tests/test_encoding.py",
    "tests/record/test_graph.py": "tests/record/projections/test_graph.py",
    "tests/record/test_narrate.py": "tests/record/projections/test_narrate.py",
}
RISES = {
    "names": {},
    "private_imports": {
        "substrate/src/substrate/runtime/producer_supervisor.py": 1,
        "substrate/src/substrate/models/ollama/connection.py": 1,
    },
}


def moved(path: str) -> str:
    if not path.startswith("substrate/"):
        return path
    inner = path.removeprefix("substrate/")
    if inner in FILES:
        return "substrate/" + FILES[inner]
    for old, new in FOLDERS:
        if inner.startswith(old):
            return "substrate/" + inner.replace(old, new, 1)
    return "substrate/" + inner.replace("tests/kernel/", "tests/runtime/", 1)


for name, rises in RISES.items():
    path = f"scripts/baselines/{name}.json"
    shown = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True, check=True)
    before = {moved(key): count for key, count in json.loads(shown.stdout).items()}
    with open(path, encoding="utf-8") as file:
        after = json.load(file)
    risen = {key: count for key, count in after.items() if count > before.get(key, 0)}
    assert risen == rises, (name, risen)
print("baselines follow the moves")
PY
```

### Content assertions

Each returns 0.

- `sh -c '! grep -nE "substrate/(src/substrate/(_support/|bus\.py|event\.py|route\.py|cli/_common\.py)|tests/(kernel|library|agents|command_line)/)" scripts/baselines/names.json scripts/baselines/private_imports.json'`
- `grep -q '"substrate/src/substrate/cli/utils.py": 5' scripts/baselines/names.json`
- `sh -c '! grep -q "substrate/src/substrate/topology/definition.py" scripts/baselines/private_imports.json'`
- `git diff --quiet HEAD -- scripts/baselines/entries`

### Command exit codes

Each returns 0.

- `uv run --project . python scripts/check_names.py`
- `uv run --project . python scripts/check_private_imports.py`
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py tests/test_fold_entries.py -q -p no:cacheprovider`

Commit in `../substrate-ui`, through its hook:

```sh
git add scripts/baselines/names.json scripts/baselines/private_imports.json
git commit -m "pass 1, card 470: the name and private-import baselines follow substrate's moved files"
```

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both checks pass against the finished substrate tree, and the only counts that rise are the two below.

## notes

The private-import baseline changes by three lines, counted on 2026-12-18 at 56 findings in 35 files and expected at 57 in 36:

| File | Change | Why |
| --- | --- | --- |
| `runtime/producer_supervisor.py` | 0 to 1 | the form puts `_EventCapExceededError` in `runtime/exceptions.py` (cards 038, 073) |
| `models/ollama/connection.py` | 0 to 1 | the form puts `_ServerError` in `models/ollama/exceptions.py` (card 192) |
| `topology/definition.py` | 1 to 0 | `_wire_kind` now lives in the module that calls it (card 032) |

The command modules import the same private helpers from `cli/utils.py` as they did from `cli/_common.py`, so their ten counts stay.

The names baseline holds 2,796 and the files have 2,007: earlier work in both repositories removed abbreviations and left the baseline as it was. `--update` writes the true counts, so some entries of substrate-ui's own files fall or go. Two files change in one commit because the hook runs both checks on every commit.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

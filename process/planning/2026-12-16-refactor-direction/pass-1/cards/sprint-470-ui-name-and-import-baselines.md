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

**2.** `--update` would also take in a new finding, so compare the result with the old counts carried to the new paths. The old counts are the committed file with the files of `scripts/baselines/entries/` applied over it, as the two checks read it. This prints `baselines follow the moves` and exits 0. In `MOVES` the first entry that a path starts with applies, so a single file stands above its folder:

```sh
PYTHONPATH=scripts uv run --project . python - <<'PY'
import json
import subprocess
from pathlib import Path

from baselines.entries import merged

MOVES = {
    "substrate/src/substrate/_support/encoding.py": "substrate/src/substrate/encoding.py",
    "substrate/src/substrate/bus.py": "substrate/src/substrate/bus/bus.py",
    "substrate/src/substrate/event.py": "substrate/src/substrate/event/event.py",
    "substrate/src/substrate/cli/_common.py": "substrate/src/substrate/cli/utils.py",
    "substrate/tests/kernel/test_event_types.py": "substrate/tests/event/test_event_types.py",
    "substrate/tests/kernel/test_routes.py": "substrate/tests/route/test_routes.py",
    "substrate/tests/kernel/test_attach.py": "substrate/tests/record/test_attach.py",
    "substrate/tests/kernel/test_locking.py": "substrate/tests/record/test_locking.py",
    "substrate/tests/kernel/": "substrate/tests/runtime/",
    "substrate/tests/library/": "substrate/tests/producer/",
    "substrate/tests/record/test_encoding.py": "substrate/tests/test_encoding.py",
    "substrate/tests/record/test_graph.py": "substrate/tests/record/projections/test_graph.py",
    "substrate/tests/record/test_narrate.py": "substrate/tests/record/projections/test_narrate.py",
    "substrate/tests/command_line/": "substrate/tests/cli/",
    "substrate/tests/agents/tools/": "substrate/tests/tools/",
    "substrate/tests/agents/tool_loop/": "substrate/tests/topologies/tool_loop/",
    "substrate/tests/agents/patterns/test_coding_": (
        "substrate/tests/topologies/coding_flow/test_coding_"
    ),
    "substrate/tests/agents/models/test_command_line_": (
        "substrate/tests/models/command_line/test_command_line_"
    ),
    "substrate/tests/agents/models/test_ollama_": "substrate/tests/models/ollama/test_ollama_",
    "substrate/tests/agents/models/": "substrate/tests/models/",
}
EXPECTED_RISES = {
    "names": {},
    "private_imports": {
        "substrate/src/substrate/runtime/producer_supervisor.py": 1,
        "substrate/src/substrate/models/ollama/connection.py": 1,
    },
}


def path_after_moves(path: str) -> str:
    for old_prefix, new_prefix in MOVES.items():
        if path.startswith(old_prefix):
            return new_prefix + path.removeprefix(old_prefix)
    return path


def find_rises(old_counts: dict[str, int], new_counts: dict[str, int]) -> dict[str, int]:
    carried = {path_after_moves(path): count for path, count in old_counts.items()}
    return {path: count for path, count in new_counts.items() if count > carried.get(path, 0)}


def load_committed_counts(baseline: Path) -> dict[str, int]:
    shown = subprocess.run(
        ["git", "show", f"HEAD:{baseline.as_posix()}"], capture_output=True, text=True, check=True
    )
    return json.loads(shown.stdout)


for name, expected in EXPECTED_RISES.items():
    baseline = Path("scripts/baselines") / f"{name}.json"
    old_counts = merged(name, load_committed_counts(baseline))
    new_counts = json.loads(baseline.read_text(encoding="utf-8"))
    rises = find_rises(old_counts, new_counts)
    if rises != expected:
        raise SystemExit(f"{name}: expected rises {expected}, found {rises}")
print("baselines follow the moves")
PY
```

### Content assertions

Each returns 0.

- `sh -c '! grep -nE "substrate/(src/substrate/(_support/|bus\.py|event\.py|route\.py|cli/_common\.py)|tests/(kernel|library|agents|command_line)/)" scripts/baselines/names.json scripts/baselines/private_imports.json'`
- `grep -q '"substrate/src/substrate/cli/utils.py": ' scripts/baselines/names.json`
- `sh -c '! grep -n "assay_repair_topology_verify" scripts/baselines/names.json'`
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

The private-import baseline held 56 findings in 35 files on 2026-12-18. Counted on the tree as cards 001–469 leave it, it holds 54 in 35. What changes in it:

| File | Change | Why |
| --- | --- | --- |
| `runtime/producer_supervisor.py` | 0 to 1 | the form puts `_EventCapExceededError` in `runtime/exceptions.py` (cards 038, 073) |
| `models/ollama/connection.py` | 0 to 1 | the form puts `_ServerError` in `models/ollama/exceptions.py` (card 192) |
| `topology/definition.py` | 1 to 0 | `_wire_kind` now lives in the module that calls it (card 032) |
| `cli/__init__.py` | 1 to 0 | `_resolve_version` moves into its one caller (card 102) |
| `cli/narrate.py` | 2 to 1 | the alias `_FAILURE_KINDS` goes (card 105) |
| `cli/run.py` | 4 to 3 | two helpers move into it, and it imports `_drive_maybe_tailing` (card 106) |

`cli/resume.py` stays at 3: one helper moves into it, and it imports `_drive_maybe_tailing` (card 121). No entry of either baseline names an `__init__.py` whose code moves to `topology.py`, nor a test file that cards 274 and 275 rename, so `MOVES` holds none of them.

In the names baseline, `research/scripts/assay_repair_topology_verify.py` goes: card 386 deletes the file. `harness/shakeout/fanout_and_polls_scene.ts` (1) comes in from `entries/harness-F17.json`, which holds it today, so the total of the check does not rise by it.

The names baseline holds 2,796, and the files have 2,007 today and 2,006 after card 386: earlier work in both repositories removed abbreviations and left the baseline as it was. `--update` writes the true counts, so some entries of substrate-ui's own files fall or go. Two files change in one commit because the hook runs both checks on every commit.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.

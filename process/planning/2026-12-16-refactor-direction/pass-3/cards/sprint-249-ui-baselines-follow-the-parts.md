---
id: 249
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 249 — substrate-ui's two baselines follow the parts

## scope

`scripts/baselines/names.json` and `scripts/baselines/private_imports.json` in `../substrate-ui` hold counts by file path, substrate's files included. Both are rewritten with their own commands against substrate as the cards before this one leave it. Both checks then pass, and no count rises but one that moved with its code.

## prerequisites

- 073 (moves the Trigger and `PerKey.fn` to `trigger/trigger.py`)
- 161 (removes `runtime/producer_supervisor.py`, which both files name)
- 201 to 236, 247, 248 (every other card of substrate built before substrate-ui's)

## where this card runs

This card changes two files in `../substrate-ui` and is built and committed in that worktree, on its branch `pass3-run2`. It is the first card built there. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
test -d node_modules || npm ci
bash scripts/install-local-substrate.sh
```

The second command prints `pass3-run2` and the third prints nothing; otherwise stop. The last one installs the substrate of `../substrate` as it stands: substrate-ui runs on an installed copy, not on the source, while the two checks read the source. The commit hook needs `node_modules`. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

**Nothing is committed in substrate-ui between card 073 and this card.** The names check fails from card 073 and the other from card 161, and the commit hook runs both.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/check_names.py`, `scripts/check_private_imports.py`, `scripts/source_files.py`, `scripts/baselines/entries.py`
- `scripts/baselines/names.json`, `scripts/baselines/private_imports.json`, `scripts/baselines/entries/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No file under `scripts/baselines/entries/` changes; its two files name no substrate path.
- Neither check is loosened.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/scripts/baselines/names.json`
- `../substrate-ui/scripts/baselines/private_imports.json`

### Edits

**1.** Rewrite both files with their own commands:

```sh
uv run --project . python scripts/check_names.py --update
uv run --project . python scripts/check_private_imports.py --update
```

**2.** `--update` would also take in a new finding, so compare the result with the old counts carried to the new paths. The old counts are the committed file with the files of `scripts/baselines/entries/` applied over it, as the two checks read it. This prints `baselines follow the parts` and exits 0:

```sh
PYTHONPATH=scripts uv run --project . python - <<'PY'
import json
import subprocess
from pathlib import Path

from baselines.entries import merged

MOVES = {
    "substrate/src/substrate/trigger/definition.py": "substrate/src/substrate/trigger/trigger.py",
    "substrate/src/substrate/runtime/producer_supervisor.py": (
        "substrate/src/substrate/producer/supervisor.py"
    ),
}


def find_rises(old_counts: dict[str, int], new_counts: dict[str, int]) -> dict[str, int]:
    carried = {MOVES.get(path, path): count for path, count in old_counts.items()}
    return {path: count for path, count in new_counts.items() if count > carried.get(path, 0)}


def load_committed_counts(baseline: Path) -> dict[str, int]:
    shown = subprocess.run(
        ["git", "show", f"HEAD:{baseline.as_posix()}"], capture_output=True, text=True, check=True
    )
    return json.loads(shown.stdout)


for name in ("names", "private_imports"):
    baseline = Path("scripts/baselines") / f"{name}.json"
    old_counts = merged(name, load_committed_counts(baseline))
    rises = find_rises(old_counts, json.loads(baseline.read_text(encoding="utf-8")))
    if rises:
        raise SystemExit(f"{name}: counts that rise: {rises}")
print("baselines follow the parts")
PY
```

### Content assertions

- `sh -c '! grep -n "runtime/producer_supervisor.py" scripts/baselines/names.json scripts/baselines/private_imports.json'`
- `grep -q '"substrate/src/substrate/trigger/trigger.py": 1' scripts/baselines/names.json`
- `grep -q '"substrate/tests/cli/test_command_line.py": 19' scripts/baselines/names.json`
- `git diff --quiet HEAD -- scripts/baselines/entries`

### Command exit codes

- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add scripts/baselines/names.json scripts/baselines/private_imports.json
git commit -m "pass 3, card 249: the name and private-import baselines follow substrate's parts"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: the two checks write their own baselines; the comparison is the one card 470 of pass 1 made.

## done criteria

Both checks pass against substrate, and no count rises beyond what its code brought with it.

## notes

What this pass changes in the two files, counted on the text the cards leave:

| File of substrate | names | private imports | Why |
| --- | --- | --- | --- |
| `trigger/trigger.py` | 0 to 1 | | `PerKey.fn` moves here from `trigger/definition.py`, which held 5 (card 073) |
| `runtime/producer_supervisor.py` | 3 to none | 1 to none | the file goes (card 161); `producer/supervisor.py` has neither finding |
| `research/swebench/solver/assemble.py` | 1 to 0 | | the local name `el` goes (card 226) |
| `tests/cli/test_command_line.py` | stays 19 | | card 213 writes `result` |

The other counts that fall were lowered by earlier work in both repositories that left the baseline as it was; `--update` writes the true counts.

Cards 237 to 246 and 261 to 267 change neither count in any file, so no later card of the pass updates the baselines. No file of substrate passes 500 lines, so the third check that reads both repositories, `check_file_size.py`, passes as it is.

Two files change in one commit because the hook runs both checks on every commit.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

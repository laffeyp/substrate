---
id: 362
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 362 — the app's two baselines follow the examples

## scope

In substrate-ui, `scripts/baselines/names.json` and `scripts/baselines/private_imports.json` count what stands in both repositories after the old examples are gone. The card is committed in substrate-ui.

## prerequisites

- 055 (the command line in its last form)
- 262 and 346 to 359 (the last removals in substrate)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/scripts/check_names.py` and `check_private_imports.py`
- `../substrate-ui/scripts/baselines/names.json` and `private_imports.json`
- `../substrate-ui/scripts/baselines/entries.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No count rises for a file that has one, and only the two modules of `examples/fanout_review/` gain an entry.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/scripts/baselines/names.json`
- `../substrate-ui/scripts/baselines/private_imports.json`

### Edits

The two files are written by their own checks; no line is typed by hand. From the root of substrate:

```
(cd ../substrate-ui && uv run --project . python scripts/check_names.py --update)
(cd ../substrate-ui && uv run --project . python scripts/check_private_imports.py --update)
```

### Content assertions

- `sh -c '! grep -nE "examples/(code_evolution[.]py|conversation/engine|conversation/instruments|spec_references)|test_code_evolution|test_topology_pressure|test_score_command" ../substrate-ui/scripts/baselines/names.json ../substrate-ui/scripts/baselines/private_imports.json'`
- The only counts that rise are those of the two modules, run before the commit:

```
sh -c 'cd ../substrate-ui && python3 - <<"END"
import json, subprocess
risen = {}
for name in ("names", "private_imports"):
    path = f"scripts/baselines/{name}.json"
    old = json.loads(subprocess.check_output(["git", "show", f"HEAD:{path}"]))
    new = json.load(open(path))
    risen |= {file: count for file, count in new.items() if count > old.get(file, 0)}
assert risen == {
    "substrate/examples/fanout_review/command_line.py": 2,
    "substrate/examples/fanout_review/topology.py": 1,
}, risen
END'
```

### Command exit codes

- `sh -c 'cd ../substrate-ui && uv run --project . python scripts/check_names.py'` returns 0
- `sh -c 'cd ../substrate-ui && uv run --project . python scripts/check_private_imports.py'` returns 0
- `sh -c 'cd ../substrate-ui && uv run --project . python -m pytest tests/test_check_baseline_gates.py -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the counts are worked out from the files and not typed.

## done criteria

Both checks pass on both repositories.

## notes

The commit is made in `../substrate-ui`, on its branch `pass4`, with that repository's hook: `git -C ../substrate-ui -c core.hooksPath=.githooks commit`.

Both checks read the Python of substrate beside substrate-ui, and fail on an entry whose file is gone. So from the first removal of a file they hold until this card, substrate-ui's hook refuses a commit; no card of the pass commits there in between.

The two new entries are the word `ref`, git's own name for what a commit is compared with, in `ReviewSubject.ref` and, in `command_line.py`, as the parameter of two functions. The old module `fanout_review.py` is in the baseline for the same word, with a count of 4. A probe ran the two checks' functions over the new files the cards quote, and found these two and no private import.

`names.json` also loses the entry of `tests/runtime/test_runtime_liveness.py`, whose one abbreviation was gone before this pass.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

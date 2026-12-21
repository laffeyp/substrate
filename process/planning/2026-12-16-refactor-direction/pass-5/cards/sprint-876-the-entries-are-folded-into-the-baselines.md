---
id: 876
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 876 — the entries are folded into the baselines

*Committed in substrate-ui.*

## scope

`fold_entries.py` folds every entry under `scripts/checks/baselines/entries/` into the shared baselines and deletes it. The empty `.gitkeep` goes, and `.dependency-cruiser.cjs` reads the folder only when it is there. Every check holds what it held.

## prerequisites

- 851, 852 (move the checks and what they read)
- 651–681, 731–763, 781–799, 821–825 (the cards that write an entry, or change the paths in one)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What goes"
- `scripts/checks/fold_entries.py`
- `scripts/checks/baselines/entries.py`
- `.dependency-cruiser.cjs`, its first 14 lines

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- What each check reads, the shared file with the entries over it, is the same before and after.
- The list of product modules the harness may import is the same.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/baselines/file_size.json`, `names.json`, `private_imports.json`, `scripts/checks/complexity_baseline.json`, `scripts/checks/dead_code_baseline.json`, `harness/library/product_imports.json`, by the script
- every file of `scripts/checks/baselines/entries/`, removed
- `.dependency-cruiser.cjs`

### Edits

Run from the root of the repository, in one `bash` shell.

1. What the checks hold now:

```
held() {
  PYTHONPATH=scripts/checks uv run --project . python - <<'PY'
import json

import check_complexity
import check_dead_code
import fold_entries
from baselines.entries import apply_products, load_entries, merged

for name in fold_entries.COUNT_NAMES:
    shared = json.loads((fold_entries.BASELINES / f"{name}.json").read_text(encoding="utf-8"))
    print(name, json.dumps(merged(name, shared), sort_keys=True))
products = json.loads(fold_entries.PRODUCT_LIST.read_text(encoding="utf-8"))
for entry in load_entries():
    products = apply_products(products, entry.get("product_imports", {}))
print("products", json.dumps(sorted(products)))
print("complexity", sorted(check_complexity.load_baseline().items()))
print("dead code", sorted(check_dead_code.load_baseline().items()))
PY
}
before=$(held)
test -n "$before"
```

2. The fold:

```
uv run --project . python scripts/checks/fold_entries.py
git rm -q scripts/checks/baselines/entries/.gitkeep
git add -A scripts/checks/baselines
test "$before" = "$(held)"
```

The last line must exit 0. If it does not, `git checkout HEAD -- scripts harness` restores the files, and the builder stops.

3. **`.dependency-cruiser.cjs`**. Old:

```js
const { readdirSync, readFileSync } = require("node:fs");
```

New:

```js
const { existsSync, readdirSync, readFileSync } = require("node:fs");
```

Old:

```js
const entryNames = readdirSync(entriesFolder).filter((name) => name.endsWith(".json")).sort();
```

New:

```js
const entryFiles = existsSync(entriesFolder) ? readdirSync(entriesFolder) : [];
const entryNames = entryFiles.filter((name) => name.endsWith(".json")).sort();
```

### Content assertions

- `sh -c 'test -z "$(git ls-files scripts/checks/baselines/entries)"'`
- `sh -c 'rm -rf scripts/checks/baselines/entries && npm run --silent cycles'`, as in a fresh clone, where git keeps no empty folder
- An entry is still read by the rule of the harness's imports. The command takes its file away again:

```
sh -c 'mkdir -p scripts/checks/baselines/entries; printf "{\"product_imports\": {\"add\": [\"src/renderer/a.ts\"]}}" > scripts/checks/baselines/entries/probe.json; node -e "const rule = require(\"./.dependency-cruiser.cjs\").forbidden.find((found) => found.name === \"harness-imports-listed-product-only\"); process.exit(rule.to.pathNot.includes(\"src/renderer/a\") ? 0 : 1)"; code=$?; rm -r scripts/checks/baselines/entries; exit $code'
```

### Command exit codes

- `bash -c 'set +e; out=$(uv run --project . python scripts/checks/check_file_size.py); code=$?; set -e; test "$code" -eq 1; test "$out" = "substrate/research/scripts/assay_swebench_confirmatory.py: 517 lines at 100 columns, over 500"'` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_fold_entries.py tests/test_check_baseline_gates.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the fold is the script that exists for it.
- 16: each count has one home again.

## done criteria

The folder of entries is gone from git, and every check but file-size passes on the shared files alone. File-size still names only `substrate/research/scripts/assay_swebench_confirmatory.py`.

## notes

A later card that needs an entry makes the folder. `entries.py` reads a missing folder as an empty one: `Path.glob` gives nothing for it in Python 3.12 to 3.14.

The complexity and dead-code files come out sorted by path, so their diff is longer than their change. The comparison of step 2 reads what they hold.

`check_file_size.py` exits 1 on this tree naming `substrate/research/scripts/assay_swebench_confirmatory.py` (517). A baseline entry for that sibling makes the commit hook report the entry stale, because the hook's staged set does not include the file. The command asserts that one line and that exit.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] The baselines by their own script, and one setting, one concept.

---
id: 1114
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1114 — the commit hook runs the structure test

*Committed in substrate-ui.*

## scope

The list of the commit hook has a hook `structure`, which runs `tests/test_structure.py`. CI runs the same list, so it runs there too. `smallest_test_set.ts` names the test for every change of Python, as it does the other tests that read the whole tree.

## prerequisites

- 1113 (the test)
- 821, 851, 900 (leave the hook's list), 943 to 955 (leave `smallest_test_set.ts`)

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `.pre-commit-config.yaml`
- `scripts/checks/smallest_test_set.ts`, `PY_TREE_SCANS`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every hook that is in the list stays, with its command and its order.
- The hook runs whichever files are staged, because an added folder or an emptied file need not be Python.

## artifact contract

### Files created

- none

### Files modified

- `.pre-commit-config.yaml`
- `scripts/checks/smallest_test_set.ts`, one line

### Edits

1. **`.pre-commit-config.yaml`**. Directly before the line `      - id: server-refs`:

```yaml
      - id: structure
        name: structure
        description: the app's Python has the modules its form names and keeps the rules for files and folders
        entry: uv run --project . python -m pytest tests/test_structure.py -q -p no:cacheprovider
        language: unsupported
        pass_filenames: false
```

2. **`scripts/checks/smallest_test_set.ts`**, in `PY_TREE_SCANS`, directly before the line `  "tests/test_substrate_import_boundary.py",`:

```ts
  "tests/test_structure.py",
```

### Content assertions

- The list has one hook more than before the commit, and the others are the same:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
import subprocess
from pathlib import Path

import yaml


def hooks(text):
    return [hook for repo in yaml.safe_load(text)["repos"] for hook in repo["hooks"]]


before = hooks(subprocess.run(
    ["git", "show", "HEAD:.pre-commit-config.yaml"], capture_output=True, text=True, check=True
).stdout)
after = hooks(Path(".pre-commit-config.yaml").read_text())
assert [hook for hook in after if hook["id"] != "structure"] == before
assert len(after) == len(before) + 1 == 22
PY
```

- The hook refuses a module the form does not name. The command takes the module away again, and exits 0 only when the hook fails:

```
sh -c 'echo "\"\"\"Says.\"\"\"" > backend/stray.py; uvx pre-commit@4.7.0 run structure --all-files > "${TMPDIR:-/tmp}/structure.out"; code=$?; rm backend/stray.py; test "$code" -ne 0 && grep -q "backend/stray.py" "${TMPDIR:-/tmp}/structure.out"'
```

### Command exit codes

- `uvx pre-commit@4.7.0 validate-config` returns 0
- `uvx pre-commit@4.7.0 run structure --all-files` returns 0
- `npx tsc -p scripts` returns 0
- `npx eslint scripts/checks/smallest_test_set.ts` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsx scripts/checks/smallest_test_set.ts` returns 0

## observation contract

None; the hook is the check.

## rules

- "The structure test" of the standard: one pytest module, run in CI and the commit hook.

## done criteria

A commit that adds a Python module without its line in the form is refused.

## notes

CI runs the test twice: in job `web`, by the list, and in job `server-tests`, with the whole suite. Both jobs check substrate out beside the app, where the form is.

The tests take under a second on the tree of `c8944615`.

The documents that count the hooks follow in 1118 to 1120.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

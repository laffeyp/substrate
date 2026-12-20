---
id: 1115
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1115 — the check of reasons fails on a folder that is gone

*Committed in substrate-ui.*

## scope

The hook `eslint-directive-reasons` fails, and names the folder, when a folder it reads holds no file of the repository. It finds what it finds today in the folders that are there.

## prerequisites

- 691, 821 (the hook's folders are `harness` and `src`), 1114

## context_files

- `../standards/python-form.md`, rule 19
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What a move takes with it"
- `.pre-commit-config.yaml`, the hook `eslint-directive-reasons`
- `scripts/checks/source_files.py`, `require_files`, for its words

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The pattern, the folders, the endings of the files and the folders passed over stay.
- A comment without a reason gives today's lines and exit code 1.

## artifact contract

### Files created

- none

### Files modified

- `.pre-commit-config.yaml`, one entry

### Edits

In the hook `eslint-directive-reasons`, the first words of its entry. Old:

```yaml
          bash -c 'bad=$(grep -rnE --include="*.ts" --include="*.tsx" --include="*.mts" --include="*.js" --include="*.mjs" --include="*.cjs"
```

New:

```yaml
          bash -c 'for folder in harness src; do
          [ -n "$(git ls-files -- "$folder")" ] || { echo "eslint-directive-reasons: $folder holds no file of the repository" >&2; exit 1; }; done;
          bad=$(grep -rnE --include="*.ts" --include="*.tsx" --include="*.mts" --include="*.js" --include="*.mjs" --include="*.cjs"
```

### Content assertions

- The folders asked for are the folders searched:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
import re
from pathlib import Path

import yaml

hooks = [hook for repo in yaml.safe_load(Path(".pre-commit-config.yaml").read_text())["repos"] for hook in repo["hooks"]]
entry = next(hook["entry"] for hook in hooks if hook["id"] == "eslint-directive-reasons")
asked = re.search(r"for folder in ([a-z ]+); do", entry).group(1).split()
searched = re.search(r'eslint-disable" ([a-z ]+) \|', entry).group(1).split()
assert asked == searched == ["harness", "src"], (asked, searched)
PY
```

- Where a folder is gone the hook fails and names it, where both are there it passes, and where a comment has no reason it fails with the old words. The program makes a small repository in a temporary folder and runs the hook's own entry in it:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
import shlex
import subprocess
import tempfile
from pathlib import Path

import yaml

hooks = [hook for repo in yaml.safe_load(Path(".pre-commit-config.yaml").read_text())["repos"] for hook in repo["hooks"]]
entry = next(hook["entry"] for hook in hooks if hook["id"] == "eslint-directive-reasons")
root = Path(tempfile.mkdtemp())


def put(name, text):
    (root / name).parent.mkdir(exist_ok=True)
    (root / name).write_text(text)
    subprocess.run(["git", "add", name], cwd=root, check=True)


def run():
    return subprocess.run(shlex.split(entry), cwd=root, capture_output=True, text=True)


subprocess.run(["git", "init", "-q"], cwd=root, check=True)
put("harness/a.ts", "// eslint-disable-next-line complexity -- one table of cases\n")
gone = run()
assert gone.returncode == 1 and "src holds no file of the repository" in gone.stderr, gone
put("src/b.ts", "export {};\n")
assert run().returncode == 0
put("src/c.ts", "// eslint-disable-next-line complexity\n")
bare = run()
assert bare.returncode == 1 and "src/c.ts:1:" in bare.stdout and "carry no reason" in bare.stderr, bare
PY
```

### Command exit codes

- `uvx pre-commit@4.7.0 validate-config` returns 0
- `uvx pre-commit@4.7.0 run eslint-directive-reasons --all-files` returns 0

## observation contract

None; the hook is the check.

## rules

- 19: a folder that is not there is an error told at once, where `grep` wrote a line nobody read and the check passed.

## done criteria

A move of `src/` or `harness/` that forgets this hook fails it.

## notes

The form asks this of every check: "A check that finds none of its files fails". Cards 891 to 895 did it for the checks in `scripts/checks/`.

The start of the entry was tried on 2026-12-20 in a small repository: without `src/` it exits 1 and names it, with it the next command is reached.

The hook does not read `scripts/`, which holds three TypeScript files and none of these comments. To add it would make the check stricter, so this card does not.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One entry of one file, one concept.

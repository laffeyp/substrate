---
id: 312
status: pending
phase: 5
pass_kind: docs
---

# Sprint 312 — the two grep gates say what they check

## scope

`scripts/check_status_literals.sh` and `scripts/check_string_loads.sh` open with a description of what they check and how they are run, without the history of it, and hold no other comment.

## prerequisites

- 011, 113 (change `check_string_loads.sh`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/check_status_literals.sh`
- `scripts/check_string_loads.sh`, as card 113 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No command of either script changes, so each matches, prints and exits as before. substrate-ui's hook runs the first by this path.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_status_literals.sh`
- `scripts/check_string_loads.sh`

### Edits

**`scripts/check_status_literals.sh`**. Old:

```bash
# One copy of the status-literal gate, run by both repos' pre-commit hooks.
# A status is compared against its enum (SessionStatus, TaskStatus, RunStatus; the generated
# web/vm/statuses.gen.ts in the client), never a retyped string that silently stops matching after
# a rename. Matches ==, !=, ===, !== against a status word in single OR double quotes, in .py, .ts
# and .tsx (lens audit F292: the old gate saw double quotes and Python only).
# Usage: check_status_literals.sh <path>...   (exit 1 and print the lines on a hit)
# Source only: a test asserting a JSON body's "status" against its wire string checks the contract.
set -u
```

New:

```bash
# Checks that no source file compares a status with a string in quotes.
#
# Usage: check_status_literals.sh <path>...
#
# It reads the .py, .ts and .tsx files under each path, prints every line that compares a status word
# in single or double quotes with ==, !=, === or !==, and exits 1 when it prints any. A status is
# compared with its enum, because a string goes on matching nothing after a rename. Tests are not
# given to it: a test that holds a JSON body's "status" to its wire string checks the contract. Run
# by the commit hooks of substrate and substrate-ui.
set -u
```

Old:

```bash
# reveal_component.ts is the dc-runtime shell UI sprint 112 replaces; the exclusion leaves with it.
if grep -rnE
```

New:

```bash
if grep -rnE
```

**`scripts/check_string_loads.sh`**, lines 2–7, as card 113 leaves them. Old:

```bash
# Plan section 7: string loads are banned outside src/substrate_command_line/. A `git grep --cached` over
# the files `git ls-files` lists, so it reads the index (the staged contents in the pre-commit
# hook, the checked-out commit in CI) and never the working tree, for import_module, __import__
# and spec_from_file_location. The `importlib` package itself is allowed: importlib.metadata and
# importlib.resources load no module by name.
# Usage: check_string_loads.sh   (exit 1 and print file:line for each hit)
```

New:

```bash
# Checks that only src/substrate_command_line/ loads a module by a name in a string.
#
# Usage: check_string_loads.sh
#
# It reads every .py file tracked under src as the git index holds it, not as the working tree does,
# prints the file and line of each import_module, __import__ and spec_from_file_location, and exits 1
# when it prints any or finds no file to read. `importlib` itself is allowed: importlib.metadata and
# importlib.resources load no module by name. Run by the commit hook and CI.
```

### Content assertions

- `sh -c '! grep -nEi "sprint|audit|plan section|F[0-9]+\b" scripts/check_status_literals.sh scripts/check_string_loads.sh'`
- No line but a comment changes:

```
sh -c '! git diff -U0 -- scripts/check_status_literals.sh scripts/check_string_loads.sh | grep -E "^[-+][^-+#]"'
```

### Command exit codes

- `bash -n scripts/check_status_literals.sh` returns 0
- `bash scripts/check_status_literals.sh src/ example_topologies/ scripts/` returns 0
- `bash scripts/check_string_loads.sh` returns 0
- `sh -c 'd=$(mktemp -d); echo "if status == \"paused\": pass" > "$d/a.py"; ! bash scripts/check_status_literals.sh "$d" >/dev/null'` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the description of a script is its usage, and holds no sprint, audit or plan number.

## done criteria

Each script says in its first line what it checks.

## notes

The exclusion of `reveal_component.ts` stays, because the file is still in substrate-ui's `_deprecated/`; the gate is not given that folder by either hook, but may be given it by hand.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

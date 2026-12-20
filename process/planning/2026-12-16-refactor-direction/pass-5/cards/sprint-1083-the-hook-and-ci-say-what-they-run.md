---
id: 1083
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1083 — the commit hook and CI say what they run

## scope

`.githooks/pre-commit` and `.github/workflows/ci.yml` each open with one description of what they run, and hold no other comment but an instruction to a tool. The names of CI's steps say what each checks.

## prerequisites

- 161, 824 (change lines of the hook)
- 312, 313 (the scripts both call say what they do)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `.githooks/pre-commit`, as card 824 leaves it
- `.github/workflows/ci.yml`
- `scripts/ci_local.sh`, as card 313 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every check of both files stays, in its order, with its command and what it prints.
- The hook still reads `src/`, `example_topologies/`, `tests/` and `scripts/`, and the app's source beside it.

## artifact contract

### Files created

- none

### Files modified

- `.githooks/pre-commit`
- `.github/workflows/ci.yml`

### Edits

Each old text stands once in its file.

**`.githooks/pre-commit`**. Old:

```bash
# pre-commit — the fast lint gates, enforced so they cannot be silently skipped (review F-1).
# ruff format --check is one of the six ci_local.sh gates; hosted Actions is startup-dead and the
# bar had degraded to "a human remembers to run the script". This runs the two fast gates on every
# commit. The FULL stack (mypy, pytest, lint-imports, conformance) stays in scripts/ci_local.sh —
# run it before every push/milestone. Activate once per clone: git config core.hooksPath .githooks
set -u
```

New:

```bash
# Formats the staged files and runs the checks that take seconds, before each commit.
#
# Turned on once in a clone: git config core.hooksPath .githooks
#
# It runs every check and exits 1 when one fails: the format, the linter, the type checker, the import
# contracts, the structure test, and five of the repository's own: no comment below the top of a file,
# a reason beside each `noqa: BLE001`, no name of the app in an import, no module loaded by a string
# outside the command line, and no status compared with a string. The last reads the app's source too,
# where substrate-ui stands beside this repository. The tests and the conformance suite are run by
# scripts/ci_local.sh.
set -u
```

These lines go:

```bash
# Sprint 224h gate: `# noqa: BLE001` with no trailing rationale is banned.
# Every wide `except Exception` catch must name the boundary (HTTP handler
# top, background sweep, mid-write read) or the class(es) the wide catch
# subsumes. Zero rationale-less BLE001 sites remain as of ee7054c6; this
# gate makes drift loud rather than silent.
```

Old:

```bash
MYPY_LOG="$(mktemp -t substrate-mypy.XXXXXX)"  # its own temp file, not a shared /tmp path (F293)
```

New:

```bash
MYPY_LOG="$(mktemp -t substrate-mypy.XXXXXX)"
```

These lines go:

```bash
# Import contracts (lens audit F061, F199): the CLI imports only api and app, and every unit
# imports only the units below it (pyproject [tool.importlinter]). About 2 s.
```

```bash
# The package's tree, names, faces, errors and docstrings (standards/python-form.md). About 1 s.
```

```bash
# Status-literal gate (Sprint 224h; UI sprint 107; lens audit F292): one script, both repos.
```

The line `# shellcheck disable=SC2086` stays.

**`.github/workflows/ci.yml`**. Old:

```yaml
name: CI

on:
```

New:

```yaml
# Runs every check of the repository on Linux and macOS, for each Python version it supports.
#
# scripts/ci_local.sh runs the same on one machine. Three things differ here. The requirements are
# installed through the index, so that the test of the installed wheel, which works offline, finds
# their metadata and wheels. The tests with a live model or the SWE-bench images are left out, because
# a runner has neither, and the rest run under an empty HOME and fail if they write there. The speed
# check of the conformance suite is left out, because it depends on the machine.
name: CI

on:
```

These comments go, each whole, and the step under it stays:

```yaml
        # pip resolves the locked pins through the index, warming the metadata as well as
        # wheels needed by the offline installed-wheel gate's fresh environment.
```

```yaml
      # UI sprint 107: the BLE001-rationale and status-literal gates lived only in the pre-commit
      # hook, which runs only where `git config core.hooksPath .githooks` was set.
```

```yaml
      # The realmodel tier needs a local Ollama and the swebench_harness tier Docker images; CI
      # runners have neither. They run locally (`-m realmodel`, `-m swebench_harness`), as the
      # tests' own docstrings say. UI sprint 106: this step ran them, and an unguarded realmodel
      # test failed every job.
      # UI sprint 107: the suite runs under an empty HOME and fails if it writes there (hermetic
      # tests; Software Engineering at Google, ch. 14). Preserve setup-uv's cache and Python
      # installation paths; resolve platform defaults before changing HOME if they are unset.
```

```yaml
      # The throughput floor (conformance check 15 / N-PERF-1) is hardware-sensitive, so it is
      # deliberately OFF the CI matrix: --no-perf makes check 15 an honest SKIP. The floor is
      # verified separately on controlled hardware (SUBSTRATE_PERF_GATE=1; see CONTRIBUTING.md).
```

```yaml
      # Sprint 175 (F13): fail CI on any commit that deletes a file under `_deprecated/`.
      # AGENTS.md hard rule 12 says restructures land as new files and the audit trail is the
      # work; retired-in-place artifacts under `_deprecated/` are the concrete pattern. The
      # guard reads git diff; needs full history so the base ref is resolvable.
```

The names of three steps. Old, and new:

```yaml
      - name: Import contract (F-API-6)
```

```yaml
      - name: Import contracts
```

Old, and new:

```yaml
      - name: Package names (plan section 7)
```

```yaml
      - name: Package names
```

Old, and new:

```yaml
      - name: String loads (plan section 7)
```

```yaml
      - name: String loads
```

### Content assertions

- `sh -c '! grep -nEi "sprint|audit|F-API|plan section|review F|hard rule" .githooks/pre-commit .github/workflows/ci.yml'`
- `sh -c '! sed -n "/^set -u/,\$p" .githooks/pre-commit | grep -E "^ *#" | grep -v "shellcheck"'`
- `sh -c '! sed -n "/^name: CI/,\$p" .github/workflows/ci.yml | grep -nE "^ *#"'`
- Nothing but a comment changes in the hook, with the one at the end of a line:

```
sh -c 'test "$(git diff -U0 -- .githooks/pre-commit | grep -E "^[-+]" | grep -vE "^(---|\+\+\+)" | grep -vE "^[-+] *(#|$)" | sed -E "s/^[-+]//; s/ +# its own temp file.*//" | sort -u | wc -l | tr -d " ")" = 1'
```

- The workflow has the steps and the commands it had:

```
sh -c 'git show HEAD:.github/workflows/ci.yml | grep -E "^ +(run|uses|uv |export|HOME|pytest|LEAKED|if |TEST_HOME|--output)" > "${TMPDIR:-/tmp}/ci-before.txt"; grep -E "^ +(run|uses|uv |export|HOME|pytest|LEAKED|if |TEST_HOME|--output)" .github/workflows/ci.yml | diff "${TMPDIR:-/tmp}/ci-before.txt" -'
```

### Command exit codes

- `bash -n .githooks/pre-commit` returns 0
- `uv run --locked --extra dev --python 3.12 python -c 'from pathlib import Path; text = Path(".github/workflows/ci.yml").read_text(); assert text.count("- name:") == 14, text.count("- name:")'` returns 0
- `bash .githooks/pre-commit` returns 0

## observation contract

The last command runs the hook itself, on a tree where only these two files are changed.

## rules

- 8, as it applies to a script: its description is its usage, and holds no sprint, audit or plan number.

## done criteria

Each file says in its first lines what it runs, and nothing in it speaks of a check, a folder or a rule that is gone.

## notes

The old comment of the hook said that the command line "imports only api and app", two modules that left long ago, and that the hook runs two checks, where it runs eleven.

`uses: actions/checkout` stands without a name, so the steps with a name are 14.

The workflow's `lint-imports`, `check_package_names.py` and `check_string_loads.sh` also run inside the step that runs the hook. They stay, because a check is not taken out by this card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

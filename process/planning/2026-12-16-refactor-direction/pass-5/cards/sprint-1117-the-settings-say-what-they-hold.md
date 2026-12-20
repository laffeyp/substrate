---
id: 1117
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1117 — the settings say what they hold

*Committed in substrate-ui.*

## scope

The settings whose comments told of sprints, audits and first runs each open with one description of what they hold and why, and have no other comment but the title beside each advisory of `audit-ci.jsonc` and the reasons inside `ruff.toml`. No setting changes its value, but for the description in `package.json`.

## prerequisites

- 602, 691, 821, 851 (change words of these comments), 1018 (leaves `ruff.toml`)
- 1114 to 1116 (leave the hook's list and `knip.jsonc`)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- the twelve files under "Files modified"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every setting reads to the same value before and after: the hooks, the jobs and their steps, the lists, the floors, the ignored patterns, the advisories.
- The reason of each ignore and each floor stays, said once.

## artifact contract

### Files created

- none

### Files modified

- `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `.github/dependabot.yml`
- `knip.jsonc`, `setup.cfg`, `.coveragerc`, `.gitignore`, `audit-ci.jsonc`, `ruff.toml`
- `electron-builder.config.js`, `.githooks/pre-commit`, `package.json`

### Edits

Run from the root of the repository, in this order.

1. The old comments go, each a whole line:

```
perl -ni -e 'print unless /^\s*#/' .pre-commit-config.yaml .github/workflows/ci.yml .github/dependabot.yml setup.cfg .coveragerc .gitignore
perl -ni -e 'print unless m{^\s*//}' knip.jsonc
perl -0pi -e 's{\A.*?(?=^\{)}{}ms' audit-ci.jsonc
perl -0pi -e 's{\A.*?(?=^const UI_COMMIT)}{}ms' electron-builder.config.js
for file in .pre-commit-config.yaml .github/workflows/ci.yml .gitignore knip.jsonc; do perl -0pi -e 's{\A\n+}{}; s{\n{3,}}{\n\n}g' "$file"; done
```

2. Each text below stands at the top of its file, before the first line that is left.

**`.pre-commit-config.yaml`**:

```yaml
# The checks a commit must pass. `.githooks/pre-commit` runs them on the staged files, and CI and
# `uvx pre-commit@4.7.0 run --all-files` run them on the whole tree.
#
# Every hook but the last two is `repo: local` and runs a tool of this repository's lockfiles, or
# vulture through `uvx` at a pinned version, so pre-commit installs no environment for it.
# `language: unsupported` runs the command as it is found on the machine. `pass_filenames: false`
# marks a command that names what it reads. ruff is given the staged files, and `--force-exclude`
# makes it pass over the folders ruff.toml excludes.
#
# `shellcheck` comes from a PyPI package that carries the program. It passes over harness/fixtures/,
# whose files the gates read byte for byte, and runs/, which holds records of runs.
#
# `gitleaks` is built by pre-commit from its tagged source. `--baseline-path` names the findings of
# the history that are no secrets, and makes it pass over that file itself. CI scans the whole history
# with the same release, so a commit made with --no-verify is read there.
```

**`.github/workflows/ci.yml`**:

```yaml
# Runs the tests and every check of the repository, on each push and pull request.
#
# substrate is checked out beside this repository, on the branch of the same name when it has one, and
# is installed from there. Both repositories are public, so no checkout needs more than the read scope
# that `permissions` gives every job.
#
# `server-tests` runs pytest under coverage. `.coveragerc` holds the floor of the total, and diff-cover
# asks for 90 per cent of the lines a pull request changes. On a push to main that comparison has
# nothing to read. Both of its steps need the whole history, to find the commit the branch left.
#
# `web` runs the list of the commit hook over the whole tree, then what is too slow for a commit: copied
# code, the window's specs under coverage, the specs of the harness's library, and the build. A step
# runs only while those before it passed, so the build stands last.
#
# `audit` and `secrets` are jobs of their own, so that a red result in one hides nothing in another.
# `audit` fails on an advisory at high or critical that audit-ci.jsonc does not list. `secrets` reads the
# whole history with the release of gitleaks the hook uses, checked against the sha256 of that release.
```

**`.github/dependabot.yml`**:

```yaml
# Asks Dependabot for weekly updates of the packages in package-lock.json and of the actions the
# workflows use. The Python packages, in uv.lock, are not among them.
```

**`knip.jsonc`**:

```jsonc
// What knip reads to find unused files, exports and dependencies. `npm run knip` runs it alone, and
// scripts/checks/check_dead_code.py compares what it finds with scripts/checks/dead_code_baseline.json.
//
// `entry` names what nothing imports: the window's and main's first modules, the utility processes
// and the search Worker, which are started by their paths, the specs, and the harness's programs. knip
// reads the scripts of package.json besides.
//
// `ignoreFiles` holds the probes, which a person runs with `npx tsx <file>`, and a sample the colours
// gate reads by its path.
//
// `ignoreDependencies`: the commit hook runs prettier through a script of substrate.
// @codemirror/language-data loads the grammars by name. electron-builder loads @electron/notarize.
// typescript-eslint depends on its plugin, and @lezer/highlight, which two modules import, comes with
// @codemirror/language. `uv` is installed beside Node and not through npm.
//
// `ignoreIssues` covers the generated files, which hold every name of a vocabulary, read or not.
```

**`setup.cfg`**:

```ini
# The settings of mutmut, which reads them from this file or from pyproject.toml and nowhere else.
# scripts/checks/mutate_changed.sh runs it.
#
# `source_paths` names what it mutates. mutmut writes every mutant of a file into that file, so the
# server's large packages are not among them. `also_copy` names what the tests import or read beside the
# mutated modules.
```

**`.coveragerc`**:

```ini
# The settings of coverage.py, which the CI job `server-tests` runs from this folder.
#
# The folders of scripts/ are named one by one, because they have no __init__.py and coverage.py would
# not report a module there that no test loads. `fail_under` is the total once measured, of lines and
# branches, rounded down. It is raised when the total rises.
```

**`.gitignore`**:

```
# What running, testing, building and packaging the app leaves here, and what holds a secret.
#
# Records of runs under runs/ are the output of a server or a test. captures/pixel/ keeps the baselines
# the pixel gate compares with, and none of its runs.
```

**`audit-ci.jsonc`**:

```jsonc
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// The settings of audit-ci, which the CI job `audit` runs as `npx audit-ci --config audit-ci.jsonc`. It
// fails on an advisory at high or critical that is not listed here, each with its title.
//
// Every advisory listed is of tar 7.5.24 and is fixed only in tar 8. Two packages hold it: app-builder-lib
// 26.15.3 ("^7.5.7") and node-gyp 12.4.0 ("^7.5.4"). An npm override to tar 8 breaks node-gyp, which
// calls `tar.extract` as a stream, a form tar 8 does not have.
//
// When a release of either takes tar 8, it is installed and the entries go. audit-ci names each one that
// the audit no longer finds.
```

**`electron-builder.config.js`**:

```js
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Copyright (C) 2026 Peter Laffey
// How electron-builder packs the app for macOS, into dist-electron/ as an app and a disk image.
//
// It uploads, publishes and updates nothing. With `mac.notarize` it signs the app, has Apple
// notarize it, staples the ticket to it and then makes the disk image. The credentials for
// Apple come from APPLE_API_KEY, APPLE_API_KEY_ID and APPLE_API_ISSUER in the environment.

```

3. **`ruff.toml`**. Old:

```toml
# The kernel's settings (substrate/pyproject.toml [tool.ruff]); UI sprint 107 aligned the two repos,
# which had linted at different line lengths and formatted only one of them.
```

New:

```toml
# The settings of ruff, the same as substrate's where both repositories have the code.
```

Old:

```toml
# _deprecated/ holds archived code kept for the audit trail, process/ the planning documents and code set
# aside in them (sprint 459), and runs/ the output of builds and gates (master plan section 7); none is built,
# shipped or tested, and none can fail a check.
```

New:

```toml
# _deprecated/ holds archived code, process/ the planning documents with code set aside in them, and
# runs/ the output of builds and gates. None is built, shipped or tested.
```

4. **`.githooks/pre-commit`**, the whole file:

```bash
#!/usr/bin/env bash
# Formats the staged files and runs the checks of .pre-commit-config.yaml on them, before each commit.
#
# Turned on once in a clone: git config core.hooksPath .githooks
# `pre-commit install` is never run, because git reads this folder.
#
# The format is a script of substrate, which stands beside this repository. The checks run through
# pre-commit, which `uvx` runs at a pinned version. A check that fails stops the commit, and its output
# says why. `git commit --no-verify` passes over them, and CI runs them again.
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v uvx >/dev/null 2>&1; then
  echo "[pre-commit] BLOCKED — uvx is not on PATH; the checks run through it (https://docs.astral.sh/uv/)." >&2
  exit 1
fi

bash ../substrate/scripts/format_staged.sh

echo "[pre-commit] running .pre-commit-config.yaml..." >&2
if ! uvx pre-commit@4.7.0 run; then
  echo "" >&2
  echo "[pre-commit] BLOCKED — a hook above failed. Fix it or --no-verify at your peril." >&2
  exit 1
fi
```

5. **`package.json`**, the value of `description`, whole:

```json
  "description": "Substrate, a macOS desktop app over a Python server that runs sessions with language models, and the programs that test it.",
```

6. The twelve files are staged, because pre-commit refuses to run with an unstaged `.pre-commit-config.yaml`:

```
git add .pre-commit-config.yaml .github/workflows/ci.yml .github/dependabot.yml knip.jsonc setup.cfg .coveragerc .gitignore audit-ci.jsonc ruff.toml electron-builder.config.js .githooks/pre-commit package.json
```

### Content assertions

- Every value is what it was:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
import configparser
import json
import re
import subprocess
import tomllib
from pathlib import Path

import yaml


def ini(text):
    parser = configparser.ConfigParser()
    parser.read_string(text)
    return {name: dict(parser[name]) for name in parser}


def jsonc(text):
    return json.loads("\n".join(line for line in text.splitlines() if not line.lstrip().startswith("//")))


def patterns(text):
    return [line for line in text.splitlines() if line and not line.startswith("#")]


def code(text):
    return text[text.index("const UI_COMMIT") :]


def without_description(text):
    return {key: value for key, value in json.loads(text).items() if key != "description"}


READERS = {
    ".pre-commit-config.yaml": yaml.safe_load,
    ".github/workflows/ci.yml": yaml.safe_load,
    ".github/dependabot.yml": yaml.safe_load,
    "knip.jsonc": jsonc,
    "audit-ci.jsonc": jsonc,
    "setup.cfg": ini,
    ".coveragerc": ini,
    "ruff.toml": tomllib.loads,
    ".gitignore": patterns,
    "electron-builder.config.js": code,
    "package.json": without_description,
}
for name, read in READERS.items():
    before = subprocess.run(["git", "show", f"HEAD:{name}"], capture_output=True, text=True, check=True).stdout
    assert read(before) == read(Path(name).read_text()), name
titles = re.findall(r"// high, tar .*\n\s+\"GHSA-", Path("audit-ci.jsonc").read_text())
assert len(titles) == len(jsonc(Path("audit-ci.jsonc").read_text())["allowlist"])
PY
```

- None of them tells history: `sh -c '! grep -nEi "sprint|lens audit|architect|first run|plan section|20[0-9]{2}-[0-9]{2}-[0-9]{2}" .pre-commit-config.yaml .github/workflows/ci.yml .github/dependabot.yml knip.jsonc setup.cfg .coveragerc .gitignore audit-ci.jsonc ruff.toml electron-builder.config.js .githooks/pre-commit package.json'`
- The hook runs the same three commands in the same order:

```
sh -c 'commands() { grep -oE "(command -v uvx|bash \.\./substrate/scripts/format_staged\.sh|uvx pre-commit@4\.7\.0 run; then)"; }; git show HEAD:.githooks/pre-commit | commands > "${TMPDIR:-/tmp}/hook-1117"; commands < .githooks/pre-commit | diff "${TMPDIR:-/tmp}/hook-1117" -'
```

- Every path the texts name is there: `sh -c 'for path in scripts/checks/check_dead_code.py scripts/checks/dead_code_baseline.json scripts/checks/mutate_changed.sh ../substrate/scripts/format_staged.sh uv.lock; do test -e "$path" || exit 1; done'`

### Command exit codes

- `bash -n .githooks/pre-commit` returns 0
- `uvx pre-commit@4.7.0 validate-config` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files .githooks/pre-commit` returns 0
- `uvx pre-commit@4.7.0 run comments --all-files` returns 0
- `uv run --project . ruff check ruff.toml server.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `node -e 'require("./electron-builder.config.js")'` returns 0
- `bash .githooks/pre-commit` returns 0, with the twelve files staged by step 6

## observation contract

The last command runs the hook itself on what is staged.

## rules

- 8, as it applies to a setting: one description of what is there, with no sprint, audit or plan number.

## done criteria

A reader of a setting learns what it holds and why each exception stands, and nothing of how it came to be.

## notes

Card 1083 of substrate gave its hook and its workflow this form.

Two texts were untrue. `dependabot.yml` said that the Python packages are those of substrate's lock, where this repository has had a lock of its own since it got a `pyproject.toml`. The hook counted thirteen checks, where there are 22.

**Left as they are:** `.gitleaks.toml`, whose comments say what its one exception is; `.git-blame-ignore-revs`, whose line gives the title of the commit it names; the steps of the workflow that name pull request 17, which are settings; and the reasons inside `ruff.toml`, each beside the codes it explains, as in substrate's `pyproject.toml`. Nothing reads the description in `package.json`: the name of the app comes from `src/main/identity.json`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One kind of change, the descriptions of the settings: one concept (C3).

---
id: 866
status: pending
phase: 5
pass_kind: docstring
---

# Sprint 866 — the install and the relaunch say what they do once

*Committed in substrate-ui.*

## scope

`install-local-substrate.sh` and `relaunch.sh` each have one description, at the top, that says what the script does and tells no history. No other comment stays but the marks shellcheck reads. No command changes.

## prerequisites

- 381, 1145, 691 (change the two scripts, or run the first)
- 851 (moves them)

## context_files

- `../standards/python-form.md`, rules 8 and 11
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- the two scripts
- `tests/test_installed_substrate_boundary.py`, which runs the first in a made-up checkout

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every line that is not a comment stays, byte for byte, in the shell and in the Python the first script holds.

## artifact contract

### Files created

- none

### Files modified

- `scripts/release/install-local-substrate.sh`
- `scripts/development/relaunch.sh`

### Edits

1. The comments go, but for the first line, the license and the marks of shellcheck:

```
perl -ni -e 'next if /^\s*#(?!!| SPDX-| Copyright | shellcheck )/; s/\s{2,}# .*$// unless /^\s*# shellcheck /; print' scripts/release/install-local-substrate.sh scripts/development/relaunch.sh
```

2. **`scripts/release/install-local-substrate.sh`**. Old:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

New:

```bash
#!/usr/bin/env bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# Install the substrate beside this checkout into the app's .venv, and check what was installed.
#
# The check compares every file of every package with its source, and refuses an editable install, an
# install from another folder and a package outside the .venv. What it found is written to
# .venv/substrate-install.json and .venv/substrate-kernel-refresh.json.
set -euo pipefail
```

3. **`scripts/development/relaunch.sh`**. Old:

```bash
# Copyright (C) 2026 Peter Laffey
set -euo pipefail
```

New:

```bash
# Copyright (C) 2026 Peter Laffey
# Stop the Electron app and the server of this checkout, and start the app again.
#
# The app runs once: an Electron process left from an earlier start holds the lock, and a new one
# exits and leaves the old window. The script stops what runs from this checkout's paths, and every
# `npm exec electron` and `electron/cli.js`, waits until the app and the server are gone, starts one
# app, and returns when its server is up. The output goes to /tmp/substrate-ui-electron.log.
set -euo pipefail
```

### Content assertions

- Nothing but comments changed, in either, and every mark of shellcheck stands:

```
bash -c '
set -eu
bare() { perl -ne "next if /^\s*#(?!!| shellcheck )/; s/\s{2,}# .*\$// unless /^\s*# shellcheck /; print"; }
for script in scripts/release/install-local-substrate.sh scripts/development/relaunch.sh; do
  diff <(git show "HEAD:$script" | bare) <(bare < "$script")
  bash -n "$script"
done
'
```

- No description tells history: `sh -c '! grep -nEi "sprint|review|20[0-9]{2}-[0-9]{2}|§" scripts/release/install-local-substrate.sh scripts/development/relaunch.sh'`

### Command exit codes

- `uvx pre-commit@4.7.0 run shellcheck --files scripts/release/install-local-substrate.sh scripts/development/relaunch.sh` returns 0
- `uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/test_shell_scripts_name_real_modules.py -q -p no:cacheprovider` returns 0

## observation contract

None; no command changes. `relaunch.sh` stops every app of this checkout, so no check runs it.

## rules

- 8 and 11: one description at the top, of what the file does.

## done criteria

Each of the two scripts is described in one place.

## notes

`install-local-substrate.sh` had no license lines and no description.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files.

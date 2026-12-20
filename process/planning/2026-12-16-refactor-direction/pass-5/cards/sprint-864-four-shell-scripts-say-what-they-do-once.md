---
id: 864
status: pending
phase: 5
pass_kind: docstring
---

# Sprint 864 — four shell scripts say what they do once

*Committed in substrate-ui.*

## scope

`release.sh`, `fetch-python-runtime.sh`, `install-local-substrate.sh` and `relaunch.sh` each have one description, at the top, that says what the script does and tells no history. No other comment stays but the marks shellcheck reads. No command changes.

## prerequisites

- 401, 402, 404, 691, 692, 821 (change the four scripts)
- 851 (moves them)

## context_files

- `../standards/python-form.md`, rule 11
- `../sdd-kit-3/AGENTS.md`
- the four scripts
- `tests/test_runtime_packaging.py`, which reads parts of `fetch-python-runtime.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every line that is not a comment stays, byte for byte, in the shell and in the Python the scripts hold.

## artifact contract

### Files created

- none

### Files modified

- `scripts/release/release.sh`, `fetch-python-runtime.sh`, `install-local-substrate.sh`
- `scripts/development/relaunch.sh`

### Edits

1. The comments go, but for the first line, the license and the marks of shellcheck:

```
perl -ni -e 'next if /^\s*#(?!!| SPDX-| Copyright | shellcheck )/; s/\s{2,}# .*$//; print' scripts/release/release.sh scripts/release/fetch-python-runtime.sh scripts/release/install-local-substrate.sh scripts/development/relaunch.sh
```

2. **`scripts/release/release.sh`**. Old:

```bash
# Copyright (C) 2026 Peter Laffey
set -euo pipefail
```

New:

```bash
# Copyright (C) 2026 Peter Laffey
# Build the app once, test that build, and install that same build.
#
#   scripts/release/release.sh                 build, sign and test; no notarization, no install
#   scripts/release/release.sh --notarize      ... and submit it to Apple's notary
#   scripts/release/release.sh --install       ... and put it in place of /Applications/Substrate.app
#
# Each stage stops the release when it fails:
#   1. Both repositories are clean, so that a release is built from commits. This script's own logs
#      in runs/packaged/ and the reports in captures/ do not count.
#   2. Lint, format, the generated kinds, the Python tests, the build, the unit specs, the vocabulary
#      and the controller against a live server. The Python tests run with an empty HOME, and a file
#      they write there stops the release.
#   3. The bundled runtime, from fetch-python-runtime.sh. One built from uncommitted work is refused.
#   4. electron-builder builds and signs, and records both commits in Info.plist.
#   5. The signature and the two commits are read back from the bundle.
#   6. The gates run against that bundle, each with a SUBSTRATE_HOME of its own. A file they write in
#      the user's real folders stops the release, and so does a change inside the signed bundle.
#   7. With --install: the running app is asked to quit, the old bundle goes to the Trash, the new
#      one is copied in, and its signature is read where it landed. An app that does not quit, as
#      with a dialog open, stops the install: a bundle is not replaced under a running app.
set -euo pipefail
```

3. **`scripts/release/fetch-python-runtime.sh`**. Old:

```bash
# Copyright (C) 2026 Peter Laffey
set -euo pipefail
```

New:

```bash
# Copyright (C) 2026 Peter Laffey
# Make the Python runtime that the packed app carries: build/python/ and build/python-native/.
#
# The interpreter is a release of python-build-standalone, pinned by PY_VER and PY_TAG. The version
# is that of the app's .venv, and the script stops when the two differ.
#
# The kernel is a wheel built from ../substrate. From a clean checkout it is built from HEAD. With
# uncommitted work it is built from the working tree, so that the work can be tried in a packed app;
# the runtime is then marked VERIFICATION_BUILD, and release.sh refuses it. The other packages are
# the pins of uv.lock, and pip resolves nothing.
#
# What is made small, and what is not:
#   - The standard library and the pure Python packages each become one zip, with their bytecode
#     beside them, because zipimport reads bytecode only there. Bytecode is made beforehand: a file
#     written inside a signed bundle breaks its seal, so Python can keep none at run time. It is
#     never checked against the time of its source.
#   - A package with a compiled extension stays a folder, because zipimport cannot load one. The
#     kernel's packages stay folders too: they ship data that they read by a path.
#
# Every module of the kernel is then imported against the runtime, without the test helpers, which
# need pytest. What cannot be imported here would fail the app's first turn.
#
# Apple allows no Mach-O code in Contents/Resources. Each such file moves to build/python-native/,
# which ships as Contents/Frameworks/python-native/, and a relative link stays at its old path. bin/
# and lib/ stay side by side there, so that the interpreter finds libpython, and no folder has a dot
# in its name, because codesign takes such a folder for a bundle. Tcl/Tk is left out.
set -euo pipefail
```

4. **`scripts/release/install-local-substrate.sh`**. Old:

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

5. **`scripts/development/relaunch.sh`**. Old:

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
# exits and leaves the old window. The script stops what runs from this checkout's paths, waits until
# it is gone, starts one app, and returns when its server is up. The output goes to
# /tmp/substrate-ui-electron.log.
set -euo pipefail
```

### Content assertions

- Nothing but comments changed, in any of the four:

```
bash -c '
set -eu
bare() { perl -ne "next if /^\s*#(?!!| shellcheck )/; s/\s{2,}# .*\$//; print"; }
for script in scripts/release/release.sh scripts/release/fetch-python-runtime.sh scripts/release/install-local-substrate.sh scripts/development/relaunch.sh; do
  diff <(git show "HEAD:$script" | bare) <(bare < "$script")
  bash -n "$script"
done
'
```

- No description tells history: `sh -c '! grep -nEi "sprint|review|20[0-9]{2}-[0-9]{2}|§" scripts/release/*.sh scripts/development/*.sh'`
- A wrong word is still refused before anything is done: `sh -c 'bash scripts/release/release.sh --nowhere 2> "$TMPDIR/release.err"; test $? -eq 2 && grep -q "unknown argument --nowhere" "$TMPDIR/release.err"'`

### Command exit codes

- `uvx pre-commit@4.7.0 run shellcheck --files scripts/release/release.sh scripts/release/fetch-python-runtime.sh scripts/release/install-local-substrate.sh scripts/development/relaunch.sh` returns 0
- `uv run --project . python -m pytest tests/test_runtime_packaging.py tests/test_installed_substrate_boundary.py tests/test_shell_scripts_name_real_modules.py -q -p no:cacheprovider` returns 0

## observation contract

None; no command changes. The release and the runtime are run at the close of the pass.

## rules

- 11: one description at the top, of what the file does.

## done criteria

Each script is described in one place.

## notes

The reasons that a reader needs to change a script safely stand in its description: why a package stays a folder, why bytecode is made beforehand, why code leaves `Resources`, and why a running app is not replaced. The dates, sprints, reviews and measured times go.

Card 854 gives `sync-kernel.sh`, the fifth shell script of these folders, its own description.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One mechanical change over four files: one concept.

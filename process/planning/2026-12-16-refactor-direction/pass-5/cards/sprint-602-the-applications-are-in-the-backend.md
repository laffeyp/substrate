---
id: 602
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 602 — the folder `launch/` is `backend/applications/`

*Committed in substrate-ui.*

## scope

`launch/` becomes `backend/applications/`, with its modules, its manifests and bundles and its `README.md`. Everything that names the folder or the package follows in the same commit. The package says in one sentence what it holds and lists its modules. In the contracts it is the lowest layer of `backend`.

## prerequisites

- 601 (the folder it goes into)
- 411, 424, 425, 510, 565 (change the folder, `bundles.py`, and the last module of `topologies/` that imported it)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What goes", "Layers" and "What a move takes with it"
- `launch/__init__.py`, `launch/catalog.py`
- `backend/trace.py`
- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `_shipped_application_bundle_roots`
- `.importlinter`
- the settings, scripts and tests the edits quote

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The five applications keep their names, their inputs and their order. The four bundles load by the same names.
- The routes `/api/applications`, `/api/topology/<name>/run`, `/api/topology/<name>/status` and `/api/runs/clear`, and the tools `run_topology`, `run_topology_poll`, `list_applications` and `list_topologies`, answer as before.
- `fault_where` names a function of the applications as before: their files are under the folder it already reads.
- `import backend.applications` loads none of its modules.
- Every module the applications could not import is still closed to them, and the applications are still closed to `topologies`.

## artifact contract

### Files created

- `backend/applications/`, by `git mv`

### Files modified

- every `.py` file that imports `launch`, every tracked file that names a path under `launch/`, and the settings, by the commands
- by hand: `backend/applications/__init__.py`, `backend/applications/catalog.py`, `backend/trace.py`, `bundles.py`, `.importlinter`, `.pre-commit-config.yaml`, `.coveragerc`, `README.md`, `docs/architecture/session-and-substrate.md`, and eight tests

### Edits

Run from the root of the repository, in one `bash` shell, in this order. Step 11 uses the list that step 3 sets.

1. The move. What git does not track under `launch/` is bytecode, and goes:

```
git mv launch backend/applications
find launch -name __pycache__ -type d -prune -exec rm -r {} +
find launch -type d -empty -delete
test ! -e launch
```

2. The entries the folder `backend` covers now. Each of these lines holds the name alone:

```
perl -ni -e 'print unless m{^\s*"?launch(/(\*\*)?)?"?,?\s*$}' electron-builder.config.js setup.cfg .jscpd.json scripts/check_dead_code.py scripts/smallest_test_set.ts
perl -ni -e 'print unless /"launch"/' scripts/check_complexity.py scripts/check_vocabulary_parity.ts
perl -pi -e 's/"launch", //' scripts/sync-kernel.sh tests/test_observation_tool.py
perl -pi -e 's/\btopologies launch command_line\b/topologies command_line/g' package.json .pre-commit-config.yaml RUNBOOK-2026-12-18-project-r13.md
perl -pi -e 's{`topologies/` and `launch/`}{`topologies/`}g unless /^\| 20\d\d-/' WORKING_AGREEMENT.md
```

3. The imports:

```
LIVE=(. ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)captures' ':(exclude)harness/fixtures' ':(exclude)web/vocabulary' ':(exclude)BLACKBOARD.md' ':(exclude)KIT_DIARY.md')
git grep -lzP '^\s*from launch\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/^(\s*from )launch(?=\.[a-z_]+ import | import )/$1backend.applications/'
```

4. **`backend/applications/__init__.py`**, the whole file. The comment it held asks what the folder launches, and the name and the first line answer it (comment 24):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The applications a session's tools and the server's routes start, each from its manifest."""

__all__ = [
    "builders",
    "catalog",
    "exceptions",
    "one_shot_runs",
    "pair_coding",
]
```

5. **`backend/applications/catalog.py`**. The comment has been carried out: the applications stand in the server (comment 25). The four lines go:

```python
# NOTE: WHAT does this launch? launch/ ... launches what? Pretty unclear from its design. I don't
# know if the separation between what I would call the server side stuff and the presentation side
# stuff, right? Electron and React, right? And then the server side stuff, I don't know if that's
# correctly boundary. Does it have the correct boundary?
```

In `load_manifests`. Old:

```python
    for package in ("launch",):
```

New:

```python
    for package in ("backend.applications",):
```

6. **`topologies/session/prompt_assembly/guidance_bundles/bundles.py`**, in `_shipped_application_bundle_roots`. Old:

```python
    for package in ("launch",):
```

New:

```python
    for package in ("backend.applications",):
```

7. **`backend/trace.py`**. The line goes:

```python
_LAUNCH_DIR = os.path.join(_PROGRAM_ROOT, "launch") + os.sep
```

In `fault_where`. Old:

```python
        if filename == _SERVER_FILE or filename.startswith(
            (_DAEMON_DIR, _TOPOLOGIES_DIR, _LAUNCH_DIR)
        ):
```

New:

```python
        if filename == _SERVER_FILE or filename.startswith((_DAEMON_DIR, _TOPOLOGIES_DIR)):
```

8. **`.importlinter`**. In `daemon-layers`, as card 601 leaves it. Old:

```ini
	(trace) | (paths) | (text_forms) | (waits) | (exceptions)
```

New:

```ini
	(trace) | (paths) | (text_forms) | (waits) | (exceptions)
	(applications)
```

The contract of the applications. Old:

```ini
[importlinter:contract:launch-below-session-service]
name = launch adapters do not import the session service or opening coordinator
type = forbidden
allow_indirect_imports = True
source_modules =
	launch
```

New:

```ini
[importlinter:contract:applications-below-session-service]
name = the applications do not import the session service or opening coordinator
type = forbidden
allow_indirect_imports = True
source_modules =
	backend.applications
```

Then every line that names `launch` alone goes: in the root packages, in the sources of five contracts that name `backend` already, in the sources of `session-below-daemon`, and in two lists of forbidden modules that name `backend` already:

```
perl -ni -e 'print unless /^\s+launch$/' .importlinter
```

9. **`.pre-commit-config.yaml`**, the hook `import-layers`. Old:

```
        description: the daemon, topologies, launch and command_line packages' layers and substrate-ui's
```

New:

```
        description: the backend, topologies and command_line packages' layers and substrate-ui's
```

In its `files`. Old:

```
backend/.*\.py|(?:topologies|launch)/.*\.py|
```

New:

```
backend/.*\.py|topologies/.*\.py|
```

**`.coveragerc`**, line 5. Old:

```
# Include the UI modules and packages, including topologies and launch. Listing scripts/ separately
```

New:

```
# Include the UI modules and packages, including topologies and backend. Listing scripts/ separately
```

10. The documents. **`README.md`**. Old:

```
| `launch/` | Product launch adapters and catalog/manifests; public examples remain in the installed library. |
```

New:

```
| `backend/applications/` | The applications a session's tools and the server's routes start: their manifests and bundles, their builders and their runs. The example topologies they run are installed with substrate. |
```

**`docs/architecture/session-and-substrate.md`**. Old:

```
| Launch adapters | `launch/` loads manifests/catalog entries and bridges launching to concrete factories; it is not the definition of a topology |
```

New:

```
| Applications | `backend/applications/` reads the applications' manifests, builds each application from the inputs of a run, and runs it; it is not the definition of a topology |
```

11. The other paths, in comments, settings, baselines and documents:

```
git grep -lzP '(?<![\w.-])launch/' -- "${LIVE[@]}" |
  xargs -0 perl -pi -e 'next if /^\| 20\d\d-/; s{(?:(?<![\w./-])|(?<=substrate-ui/))launch/(?=(?:README|__init__|builders|catalog|exceptions|manifests|one_shot_runs|pair_coding)\b|["`*,. )]|$)}{backend/applications/}g'
```

12. The tests that name the folder.

**`tests/test_server_faults.py`**. The line goes:

```python
import launch
```

Old:

```python
    assert trace._LAUNCH_DIR == str(Path(launch.__file__).resolve().parent) + os.sep
```

New:

```python
    assert one_shot_runs.__file__.startswith(trace._DAEMON_DIR)
```

**`tests/test_check_complexity.py`**. Old:

```python
    (repo / "launch").mkdir()
    (repo / "launch" / "catalog.py").write_text("", encoding="utf-8")
```

New:

```python
    (repo / "backend" / "applications").mkdir()
    (repo / "backend" / "applications" / "catalog.py").write_text("", encoding="utf-8")
```

Old, as step 11 leaves it:

```python
        "backend/sessions/turn.py",
        "topologies/session/__init__.py",
        "topologies/session/turn_execution/queue.py",
        "backend/applications/catalog.py",
        "command_line/chat.py",
```

New:

```python
        "backend/applications/catalog.py",
        "backend/sessions/turn.py",
        "topologies/session/__init__.py",
        "topologies/session/turn_execution/queue.py",
        "command_line/chat.py",
```

**`tests/test_check_dead_code.py`**. The line goes:

```python
    assert "launch" in command
```

**`tests/test_sync_kernel.py`**. Old:

```
launch/new.py backend/new.py
```

New:

```
backend/applications/new.py backend/new.py
```

**`tests/orchestration/applications/test_application_manifests.py`**. Old:

```python
    root = tmp_path / "launch" / "manifests"
    root.mkdir(parents=True)
    monkeypatch.setattr("launch.catalog.files", {"launch": tmp_path / "launch"}.__getitem__)
    return root
```

New:

```python
    root = tmp_path / "manifests"
    root.mkdir()
    packages = {"backend.applications": tmp_path}
    monkeypatch.setattr("backend.applications.catalog.files", packages.__getitem__)
    return root
```

**`tests/orchestration/applications/test_shipped_manifests.py`**. Old:

```python
def test_launch_holds_every_shipped_manifest() -> None:
    with as_file(files("launch").joinpath("manifests")) as root:
```

New:

```python
def test_the_applications_package_holds_every_shipped_manifest() -> None:
    with as_file(files("backend.applications").joinpath("manifests")) as root:
```

**`tests/orchestration/bundles/test_shipped_bundles.py`**. Old:

```python
    [("session", "launch"), ("launch",)],
```

New:

```python
    [("session", "applications"), ("applications",)],
```

Old:

```python
    app_packages = {"launch": tmp_path / "launch"}
    bundle_dirs = {
        "session": session_root / "shared",
        "launch": app_packages["launch"] / "manifests" / "shared.bundle",
    }
```

New:

```python
    app_packages = {"backend.applications": tmp_path / "applications"}
    bundle_dirs = {
        "session": session_root / "shared",
        "applications": tmp_path / "applications" / "manifests" / "shared.bundle",
    }
```

**`tests/orchestration/drivers/test_harness_driver_profiles.py`**. The line goes:

```python
    ROOT / "launch": 1,
```

**`tests/orchestration/test_modules_import_alone.py`**. In `_PROGRAM` the line goes:

```python
    "launch",
```

In `_EXPECTED`, as card 424 leaves it. Old:

```python
    "launch": {
        "launch",
        "launch.builders",
        "launch.catalog",
        "launch.exceptions",
        "launch.one_shot_runs",
        "launch.pair_coding",
    },
```

New:

```python
    "backend/applications": {
        "backend.applications",
        "backend.applications.builders",
        "backend.applications.catalog",
        "backend.applications.exceptions",
        "backend.applications.one_shot_runs",
        "backend.applications.pair_coding",
    },
```

In the parameters, the pair changes and nothing else of the line. Old:

```python
("launch", 1)
```

New:

```python
("backend/applications", 1)
```

13. The format, and the new files known to git:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
npx prettier --write --log-level warn scripts/smallest_test_set.ts scripts/check_vocabulary_parity.ts
git add -A backend
```

### Content assertions

- `test ! -e launch`
- `sh -c 'test "$(git ls-files backend/applications | wc -l)" -eq "$(git ls-tree -r --name-only HEAD launch | wc -l)"'`
- Nothing live names the old folder or the old package:

```
sh -c '! git grep -nP "^\s*\"?(from|import) launch\b|[\"\x27]launch(\.[a-z_.]+)?[\"\x27]|(?<![\w./-])launch/" -- "*.py" "*.json" "*.js" "*.cfg" "*.yaml" "*.md" scripts .importlinter ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)harness" ":(exclude)web/vocabulary" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" ":(exclude)tests/test_daemon_descriptor_bound.py" ":(exclude)tests/test_daemon_open_file_limit.py" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'
```

- `sh -c '! grep -nE "^[[:space:]]+launch$|contract:launch" .importlinter'`
- The face lists every module and loads none:

```
uv run --project . python -c '
import sys
from pathlib import Path
import backend.applications as applications
modules = {path.stem for path in Path("backend/applications").glob("*.py")} - {"__init__"}
assert set(applications.__all__) == modules, modules ^ set(applications.__all__)
assert not [name for name in sys.modules if name.startswith("backend.applications.")]
'
```

- The manifests and the bundles are found by the name of the package:

```
uv run --project . python -c '
from backend.applications.catalog import load_manifests
from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle
assert list(load_manifests(on_error="raise")) == ["best_of_n_verified", "code_review", "daily", "pair_coding", "research_sweep"]
for name in ("best_of_n_verified", "code_review", "pair_coding", "research_sweep"):
    assert load_bundle(name).methodology, name
'
```

- The applications may import no other module of the backend, and `topologies` none of the backend. Each command puts the file back, and exits 0 only when `lint-imports` exits 1:

```
sh -c 'cp backend/applications/pair_coding.py "$TMPDIR/pair_coding.py.kept"; printf "from backend import waits\n" >> backend/applications/pair_coding.py; uv run --project . lint-imports >/dev/null; code=$?; cp "$TMPDIR/pair_coding.py.kept" backend/applications/pair_coding.py; test "$code" -eq 1'
sh -c 'printf "from backend.applications import catalog\n" >> topologies/session/termination.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- topologies/session/termination.py; test "$code" -eq 1'
```

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `npm run --silent signals` returns 0
- `npx prettier --check --log-level warn scripts/smallest_test_set.ts scripts/check_vocabulary_parity.ts` returns 0
- `npx eslint scripts/smallest_test_set.ts scripts/check_vocabulary_parity.ts` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/sync-kernel.sh` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/test_server_applications_223.py tests/test_server_topology_status_225d.py tests/test_run_routes_182.py tests/test_pair_coding_composite_225c.py tests/test_server_records_bundles.py tests/orchestration/bundles tests/orchestration/command_line/test_chat_slash_commands.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

`test_observation_tool.py` starts `server.py` from a copy of the checkout that holds no `launch/`, and plays a session against it. The tests of the routes start applications of both kinds on a served backend. The packaged app is built at the close of the pass, with `backend/**` unpacked beside `server.py`.

## rules

- 5: the package is a collection, so its face lists its modules and imports none.
- 9: the applications are the lowest layer of the backend, and `topologies` imports nothing of them.
- 17: the folder is named for what it holds (comments 24 and 25).

## done criteria

The applications stand in `backend/applications/`, nothing outside history names `launch/`, and every application starts as before.

## notes

Why the face imports nothing. `bundles.py` finds the bundles of the applications with `importlib.resources.files("backend.applications")`, which imports the package. A face that imported its modules would make each listing of the bundles, and the command line's `chat`, load the example topologies and the runs.

What `session-below-daemon` asked of `launch` other contracts ask of `backend` already: `daemon-not-server`, `public-names-only`, `no-test-helpers-or-command-line-of-substrate`, and the new line of `daemon-layers` for the rest of the backend. The form takes `launch` out of its sources.

Two assertions and a parameter of the tests named the folder (C12). `trace._LAUNCH_DIR` is gone, and the test asks instead that the applications' files are under the folder `fault_where` reads. The list of the checks no longer holds `launch`, because `backend` covers it. The list of the modules that must import alone keeps the six names of the applications, and `backend` takes them in a second time.

`../substrate/docs/design/string-literal-discipline.md` names `launch/catalog.py` in two lines. It is in the other repository, so `closing` has it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moved, with what names it: one concept.

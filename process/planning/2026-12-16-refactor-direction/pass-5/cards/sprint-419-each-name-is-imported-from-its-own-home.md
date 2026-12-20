---
id: 419
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 419 — each name is imported from its own home

*Committed in substrate-ui.*

## scope

Every file that imports from `substrate_boundary` imports each name from the module that defines it, and `substrate_boundary.py` goes, with every setting that names it. The test that held the modules at the root to that file holds them to the public names of substrate.

## prerequisites

- 405–418 (the new packages are imported; the tool loop, the generated names, `session_errors`, the gates and the test of the install have left the boundary)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, the row of `substrate_boundary.py`
- `substrate_boundary.py`, as card 413 leaves it
- `server.py`
- `.importlinter`, `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`
- `scripts/check_complexity.py`, `scripts/check_dead_code.py`, `scripts/check_shape.py`
- `tests/test_substrate_import_boundary.py`, `tests/test_observation_tool.py`, `tests/orchestration/test_modules_import_alone.py`
- `WORKING_AGREEMENT.md`, the rows the edits quote

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each name is the object the boundary gave. `api.read_record` was `substrate.read_record`, and so for every name of `api` but `BundleNotFoundError`, which is the session's own.
- An import that stands inside a function stays there, and an import marked `noqa: E402` keeps the mark.
- `session_topology(config=SessionConfig(…))` gets the settings the boundary's `session_topology(…)` got.
- Every other module the settings name stays in them.

## artifact contract

### Files created

- none

### Files modified

- `substrate_boundary.py`, removed
- every `.py` file that imports from it, by the command: eleven of `daemon/`, `server.py`, `demo_topologies.py`, `gen_demo_records.py`, `scripts/read_trace.py`, four of `harness/`, and the tests
- `server.py`, one line of its docstring
- the settings that name the file: `.importlinter`, `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`, `scripts/check_complexity.py`, `scripts/check_dead_code.py`, `scripts/check_shape.py`, `tests/test_observation_tool.py`, `tests/orchestration/test_modules_import_alone.py`
- `tests/test_substrate_import_boundary.py`
- `WORKING_AGREEMENT.md`, seven places

### Edits

Run from the root of the repository, in this order.

1. The importers. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import re
import subprocess
from collections import defaultdict
from pathlib import Path

SESSION = "topologies.session"
NAMES = {
    "substrate": "FsyncError Initial PRODUCER_CANCELLED PRODUCER_STARTED PerEvent Producer "
    "ProducerCancelled ProducerNotFoundError RUN_FINALISED RUN_STARTED RecordGapError "
    "RecordNotAtRestError Runtime SequenceOutOfRangeError Topology Trigger View ViewName "
    "all_completed any_of attach describe_error explain_producer first_divergence "
    "pause_await_input quiescence read_record run_graph substrate_home threshold_count "
    "trace_ancestry",
    "substrate_assays.assay_format": "ReportFile read_meta read_report read_rows report_path "
    "write_report",
    "substrate_command_line.interpreter": "release_python_home",
    "substrate_language_models.command_line.responder": "CommandLineResponder",
    "substrate_language_models.deterministic_responder": "DeterministicResponder",
    "substrate_language_models.model_call": "ModelRequest ModelResponse ModelUsage",
    "substrate_testing.assertions": "assert_event assert_no_event",
    "substrate_tools.background_tasks": "TaskTable",
    "substrate_tools.suite": "file_and_shell_suite",
    "substrate_tools.tool": "Tool",
    "command_line": "daemon_client",
    f"{SESSION}.build_and_review_runs.run_specification": "RunSpec",
    f"{SESSION}.child_session_delegation.delegate_tool": "prefix_context_slice",
    f"{SESSION}.events": "FileWritten FinalAnswer ModelReply Park Returned SessionEndRequested "
    "SessionWarning ToolCall ToolResult UserMessage",
    f"{SESSION}.language_analysis.view": "language_view",
    f"{SESSION}.prompt_assembly.guidance_bundles.bundles": "BundleNotFoundError",
    f"{SESSION}.prompt_assembly.guidance_bundles.guidance_level": "GuidanceLevel "
    "guidance_bundle guidance_level",
    f"{SESSION}.prompt_assembly.roles": "resolve_role_prompt",
    f"{SESSION}.session_vocabulary.controls": "Control",
    f"{SESSION}.topology_configuration": "SessionConfig",
    f"{SESSION}.topology_definition": "session_topology",
}
HOME = {name: module for module, names in NAMES.items() for name in names.split()}


def with_configurations(text):
    lines = text.splitlines(keepends=True)
    calls = [
        node
        for node in ast.walk(ast.parse(text))
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "session_topology"
    ]
    for call in sorted(calls, key=lambda node: node.lineno, reverse=True):
        last, end = lines[call.end_lineno - 1], call.end_col_offset
        lines[call.end_lineno - 1] = f"{last[:end]}){last[end:]}"
        first, start = lines[call.lineno - 1], call.func.end_col_offset + 1
        lines[call.lineno - 1] = f"{first[:start]}config=SessionConfig({first[start:]}"
    return "".join(lines)


def read_through(tree, node, name):
    functions = (ast.FunctionDef, ast.AsyncFunctionDef)
    around = [f for f in ast.walk(tree) if isinstance(f, functions) and node in ast.walk(f)]
    return {
        use.attr
        for use in ast.walk(around[-1] if around else tree)
        if isinstance(use, ast.Attribute) and ast.unparse(use.value) == name
    }


def wanted_by(tree, node):
    wanted = defaultdict(list)
    for alias in node.names:
        if alias.name == "api":
            for name in sorted(read_through(tree, node, alias.asname or "api")):
                wanted[HOME[name]].append(name)
        elif alias.name == "workspace":
            wanted[f"{SESSION}.workspace_access"].append("git_rules as workspace")
        else:
            wanted[HOME[alias.name]].append(ast.unparse(alias))
        if alias.name == "session_topology":
            wanted[HOME["SessionConfig"]].append("SessionConfig")
    return wanted


def rewritten(text):
    if re.search(r"from substrate_boundary import [^(]*\bsession_topology\b", text):
        text = with_configurations(text)
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    imports = [node for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    old = sorted(
        (node for node in imports if node.module == "substrate_boundary"),
        key=lambda node: node.lineno,
    )
    known = {
        (node.module, alias.name)
        for node in imports
        if node.col_offset == 0 and node not in old
        for alias in node.names
    }
    blocks = []
    for node in old:
        indent = " " * node.col_offset
        note = "  # noqa: E402" if "noqa: E402" in lines[node.lineno - 1] else ""
        block = []
        for module, names in wanted_by(tree, node).items():
            new = [name for name in dict.fromkeys(names) if (module, name) not in known]
            if new:
                block.append(f"{indent}from {module} import {', '.join(new)}{note}\n")
            if not indent:
                known.update((module, name) for name in new)
        blocks.append((node, block))
    for node, block in reversed(blocks):
        lines[node.lineno - 1 : node.end_lineno] = block
    return re.sub(r"(?<![\w.\"'`/])(?:substrate_)?api\.(?=[A-Za-z_])", "", "".join(lines))


skipped = [":(exclude)_deprecated", ":(exclude)runs", ":(exclude)process"]
found = subprocess.run(
    ["git", "grep", "-l", "from substrate_boundary import", "--", "*.py", *skipped],
    capture_output=True,
    text=True,
    check=True,
)
for path in map(Path, found.stdout.splitlines()):
    path.write_text(rewritten(path.read_text()))
PY
git rm substrate_boundary.py
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

2. The settings, where the name has a line of its own: twice in `.importlinter` and in `electron-builder.config.js`, once in each of the others:

```
perl -ni -e 'print unless /^\s*"?substrate_boundary(\.py)?"?,?\s*$/' .importlinter electron-builder.config.js .jscpd.json setup.cfg scripts/check_complexity.py scripts/check_dead_code.py tests/orchestration/test_modules_import_alone.py
```

**`scripts/check_shape.py`**, line 65. The line goes:

```python
    Check("substrate_boundary_files", re.compile(r"substrate_boundary")),
```

**`tests/test_observation_tool.py`**, as card 416 leaves it. Old:

```python
COPIED_FILES = ("server.py", "substrate_boundary.py", "signals_gen.py")
```

New:

```python
COPIED_FILES = ("server.py", "signals_gen.py")
```

3. **`server.py`**, in its docstring. Old:

```
Reads go through `substrate.api`. The server uses the stdlib `http.server` and `msgspec`, which
substrate ships. The records it serves are the generated `runs/*.record` and the session records;
a live `attach()` source goes through the same read code. It lists its own work only: the records
under `runs/` and the applications of its catalog.
```

New:

```
Reads go through substrate's public names. The server uses the stdlib `http.server` and `msgspec`,
which substrate ships. The records it serves are the generated `runs/*.record` and the session
records; a live `attach()` source goes through the same read code. It lists its own work only: the
records under `runs/` and the applications of its catalog.
```

4. **`tests/test_substrate_import_boundary.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The modules at the root import substrate by its public names. import-linter cannot see a module
that is in no package, so this reads those modules, and holds them to what the contract
`public-names-only` of `.importlinter` forbids the packages."""

from __future__ import annotations

import ast
import configparser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MODULES = sorted(ROOT.glob("*.py"))


def imported_modules(path: Path) -> set[str]:
    imported: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
        elif isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
    return imported


def closed_modules() -> list[str]:
    contracts = configparser.ConfigParser()
    contracts.read(ROOT / ".importlinter", encoding="utf-8")
    return contracts["importlinter:contract:public-names-only"]["forbidden_modules"].split()


def is_closed(module: str) -> bool:
    if any(module == closed or module.startswith(f"{closed}.") for closed in closed_modules()):
        return True
    package, *inside = module.split(".")
    return package.startswith("substrate") and any(part.startswith("_") for part in inside)


def test_the_root_holds_modules_that_import_substrate() -> None:
    assert any("substrate" in imported_modules(path) for path in MODULES)


@pytest.mark.parametrize("path", MODULES, ids=lambda path: path.name)
def test_a_module_at_the_root_imports_public_names_alone(path: Path) -> None:
    assert [module for module in sorted(imported_modules(path)) if is_closed(module)] == []
```

5. **`tests/test_workspace_temp_paths_093c.py`**, after step 1 has updated its imports. The retained-workspace fixture must not depend on this checkout being outside a temporary directory. Old:

```python
def test_recent_workspaces_hides_stored_temp_rows(tmp_path: Path) -> None:
    real = Path(__file__).resolve().parent.parent
```

New:

```python
def test_recent_workspaces_hides_stored_temp_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = Path("/Users/someone/Documents/project")
    is_directory = Path.is_dir

    def directory_exists(path: Path) -> bool:
        return path == real or is_directory(path)

    monkeypatch.setattr(Path, "is_dir", directory_exists)
```

Only the outside filesystem existence check is stood in for. Keep both assertions: the real temporary path is hidden and the explicit non-temporary fixture is retained. No directory outside the test is created. Format the changed test before checks: `uv run --project . ruff format tests/test_workspace_temp_paths_093c.py`.

6. **`WORKING_AGREEMENT.md`**. These seven prose blocks are inline substrings of their paragraphs. Replace each once, excluding the closing fence's preceding newline, and keep the rest of the paragraph unchanged. The row of the daemon's modules. Old:

```
top-level modules such as `server.py` and `substrate_boundary.py` are not in grimp's graph, so that contract does not see them;
```

New:

```
top-level modules such as `server.py` are not in grimp's graph, and `tests/test_substrate_import_boundary.py` holds them to that contract;
```

The row of the command line's verbs. Old:

```
only `substrate_boundary.py` (outside the graph) and `tests/` import it
```

New:

```
only `server.py` (outside the graph) and `tests/` import it
```

The row of the client of the daemon. Old:

```
`substrate_boundary.daemon_client` re-exports it for `server.py` until daemon DM21 ends that use;
```

New:

```
`server.py` reads its default host and port from it;
```

The row of a session's tools. Old:

```
imports neither `daemon` nor `command_line` nor `substrate_boundary`.
```

New:

```
imports neither `daemon` nor `command_line`.
```

The row of `prompt_after_change.py`. Old:

```
Imports `substrate_boundary` by a path hack, `parents[2]` of the file; card H2b-8 replaces it.
```

New:

```
Reads the record with `substrate.read_record`.
```

"Dead-code detection, Python", as card 416 leaves it. Old:

```
`command_line/`, `demo_topologies.py`, `substrate_boundary.py`,
```

New:

```
`command_line/`, `demo_topologies.py`,
```

"Mutation testing, Python", as card 416 leaves it. Old:

```
`source_paths` names `demo_topologies.py`, `substrate_boundary.py`,
```

New:

```
`source_paths` names `demo_topologies.py`,
```

### Content assertions

- `test ! -e substrate_boundary.py`
- `sh -c '! git grep -n "substrate_boundary" -- ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures" ":(exclude)BLACKBOARD.md" ":(exclude)RUNBOOK-2026-12-18-project-r13.md"'`
- `sh -c '! git grep -nP "(?<![\w.])(substrate_)?api\.[A-Za-z_]+\(" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`
- The rewritten test fails for a closed module. The command puts the file back as it was, and exits 0 only when pytest exits 1:

```
sh -c 'cp server.py "$TMPDIR/server.py.kept"; printf "import substrate.utils\n" >> server.py; uv run --project . python -m pytest tests/test_substrate_import_boundary.py -q -p no:cacheprovider >/dev/null; code=$?; cp "$TMPDIR/server.py.kept" server.py; test "$code" -eq 1'
```

- `node -e 'const built = require("./electron-builder.config.js"); for (const list of [built.asarUnpack, built.files]) if (!["server.py", "demo_topologies.py", "signals_gen.py"].every((name) => list.includes(name))) process.exit(1)'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check server.py tests/test_substrate_import_boundary.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/test_assay_report_route.py tests/test_server_records_bundles.py tests/test_server_session_create.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

`test_observation_tool.py` starts a daemon from a copy of the checkout that holds no `substrate_boundary.py` and plays a session against it. `test_modules_import_alone.py` imports every module of the program by itself: the boundary loaded most of it at once, and could have hidden a cycle.

## rules

- 2: the app uses the public names of substrate, and the test and the contract read one list of what is closed.
- 11: a module that hides nothing goes; each importer names what it needs.
- 12: `session_topology` had a second form in the boundary, and one is left.
- 21: the test asks one thing of each module at the root.

## done criteria

Nothing in the app names `substrate_boundary`, and each name is imported from the module that defines it.

## notes

E5 correction, 2026-12-20: the broader test run correctly filtered the checkout under `/private/tmp`, exposing a test that assumed its own repository was a non-temporary workspace. It now supplies an explicit non-temporary path and stands in only for `Path.is_dir`; the actual path classifier and all retained/hidden assertions still run. Card 953 no longer needs a repository-relative locator for this test.

The two tests of `test_substrate_import_boundary.py` named the path this card removes (C12). What they asked stays asked: no module at the root imports a private module of substrate. The file keeps its name, which `CHUNKS.md` lists for `app-tests-daemon`.

`daemon_client` is the app's own, and `server.py` took it through the boundary. The contract `nothing-imports-command-line` speaks of packages and does not see `server.py`.

The program knows only the names its importers use. It stops with a `KeyError` at any other, before it writes that file.

The writer ran the program's functions over the files of `c8944615` in memory: the 70 files it rewrites have no name left to the boundary, none bound twice, and no finding of ruff. With today's paths, mypy took the rewritten `server.py` and `daemon/`, and each of their 39 modules imported alone.

`harness/fixtures/markdown/runbook.md` is a frozen text that a gate opens as it is. The runbook of 2026-12-18 tells what happened, and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module removed, with its importers and what names it: one concept.

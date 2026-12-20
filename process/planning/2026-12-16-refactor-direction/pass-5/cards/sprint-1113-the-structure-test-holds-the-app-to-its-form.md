---
id: 1113
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1113 — the structure test holds the app to its form

*Committed in substrate-ui, but for the form, which is committed in substrate, first, as a commit of its own with the same card number.*

## scope

`tests/test_structure.py` compares the app's Python with the tree of `FORM-substrate-ui.md`, module by module, and asks of it what the standard lists under "The structure test". The form's tree, which said "from" a folder where the modules keep their names, writes every module out.

## prerequisites

- 421 to 619 and 626 to 645 (the modules and faces as they end), 852 (three modules are left at the root)
- 941 to 1018 (the folders of the tests)
- 315 (the form of the test in substrate), 1111, 1112

## context_files

- `../standards/python-form.md`, rules 2, 5 to 8 and 10, and "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The Python" and "Tests"
- `../substrate/tests/test_structure.py`, as card 1081 leaves it
- `vulture_whitelist.py`, as card 628 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No module of the app changes but the description of `vulture_whitelist.py`.
- The form chooses no name: each module in its tree is one that stands when the card runs.

## artifact contract

### Files created

- `tests/test_structure.py`

### Files modified

- `vulture_whitelist.py`, its description
- in substrate: `process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, one block and the paragraph under it (checklist F4)

### Edits

1. **`FORM-substrate-ui.md`**, in substrate, under "The Python". The whole first block of code of that section goes, from the line `server.py                     starts the backend` to the line that ends `keeps its name, but for the table below`, with its two fences. In its place:

````
```
server.py                     starts the backend
signals_gen.py                generated from the signal vocabulary
vulture_whitelist.py          read by vulture, beside the modules
backend/                      the server
  __init__.py
  app_state.py
  exceptions.py
  exchange.py
  handler.py
  listeners.py
  paths.py
  process.py
  text_forms.py
  trace.py
  waits.py
  application_services/
    __init__.py
    owners.py
    shutdown.py
  applications/               the example topologies and sessions a session's tools and the server's routes start
    __init__.py
    builders.py
    catalog.py
    exceptions.py
    one_shot_runs.py
    pair_coding.py
    README.md
    manifests/                the five *.manifest.toml and the four *.bundle folders
  drivers/
    __init__.py
    login.py
    routes.py
  runs/
    __init__.py
    routes_records.py
    routes_topology.py
  sessions/
    __init__.py
    language.py
    lifecycle.py
    routes_agent.py
    routes_catalog.py
    routes_edit.py
    routes_end.py
    routes_events.py
    routes_open.py
    routes_turn.py
    routes_work.py
  workspace/
    __init__.py
    exceptions.py
    git.py
    listing.py
    read.py
    routes_read.py
    routes_search.py
    routes_write.py
    search.py
command_line/                 `python -m command_line <verb>`
  __init__.py
  __main__.py
  builder.py
  bundle.py
  chat.py
  chat_stream.py
  configuration.py
  console.py
  daemon.py
  daemon_client.py
  exceptions.py
  handoff.py
  language.py
  session.py
topologies/
  __init__.py
  session/
    __init__.py
    configuration.py
    events.py
    exceptions.py
    predicates.py
    termination.py
    topology.py               class SessionTopology
    build_and_review_runs/
      __init__.py
      build.py
      report.py
      report_topology.py
      review.py
      run_specification.py
      run_table.py
      run_tool.py
      start.py
    child_session_delegation/
      __init__.py
      child_session.py
      delegate_tool.py
    language_analysis/
      __init__.py
      child_process.py
      exceptions.py
      lines.py
      producer.py
      settings.py
      view.py
      views_cache.py
      text_measurement/
        __init__.py
        drift.py
        lexicon.py
        measures.py
        profile.py
        relation.py
        text.py
        catalog/
          __init__.py
          form.py
          lexicon.py
          measure.py
          relation.py
    model_drivers/
      __init__.py
      cli_catalog.py
      cli_versions.py
      context_window.py
      driver.py
      mcp_channel.py
      model_class.py
      ollama_probe.py
      responders.py
      response_execution.py
      roster.py
    producers/
      __init__.py
      lifecycle.py
      model_step.py
      registrations.py
    prompt_assembly/
      __init__.py
      baseline.py
      continued_session.py
      fragments.py
      history_window.py
      interrupt_fragment.py
      model_prompt.py
      notices.py
      resource_names.py
      roles.py
      session_prompt_producer.py
      guidance_bundles/
        __init__.py
        bundles.py
        exceptions.py
        guidance_level.py
        template.py
      model_skills/
        __init__.py
        skills.py
    session_inputs/
      __init__.py
      append.py
      attachments.py
      cancel_wait.py
      input_producer.py
      interrupt.py
    session_management/
      __init__.py
      background_work.py
      ending.py
      program_dependencies.py
      removal.py
      sessions.py
      state_folders.py
      session_catalog/
        __init__.py
        catalog.py
        end_callbacks.py
        exceptions.py
        manifest.py
        manifest_edits.py
        manifest_file.py
        name_index.py
        record_status.py
        status_buckets.py
      session_creation/
        __init__.py
        claude_code_transcript.py
        from_manifest.py
    session_records/
      __init__.py
      catalog.py
      context_slice.py
      current_record.py
      damage.py
      handoff_measure.py
      record_tail.py
      session_record.py
      views.py
      run_lineage/
        __init__.py
        parent_links.py
        run_record.py
        run_sequence.py
    session_tools/
      __init__.py
      assembly.py
      listings.py
      run_topology.py
    session_vocabulary/
      __init__.py
      controls.py
      kinds.py
      prompt_sources.py
    triggers/
      __init__.py
      ending_message.py
      factories.py
      inputs.py
    turn_execution/
      __init__.py
      dispatcher.py
      exceptions.py
      handles.py
      queue.py
      runtime_setup.py
      threads.py
    views/
      __init__.py
      projections.py
      turn_state.py
    workspace_access/
      __init__.py
      exceptions.py
      folder.py
      git_rules.py
      recent_workspaces.py
```

`tests/test_structure.py` of substrate-ui reads this block: every Python module of the app, by name. A folder that holds data alone, such as `shipped/` or `manifests/`, is not compared. The card that adds, renames or removes a module changes its line here.

`backend/` is the former `daemon/`, and `backend/applications/` the former `launch/`. In `topologies/session/`, `configuration.py` was `topology_configuration.py` and `topology.py` was `topology_definition.py`.
````

This file is committed in substrate before the next step.

2. **`tests/test_structure.py`**, new:

```python
"""Checks the app's Python against its form and the rules of python-form.md for files and folders."""

from __future__ import annotations

import ast
import builtins
import re
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FORM_FILE = (
    ROOT.parent / "substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md"
)
PACKAGES = tuple(ROOT / name for name in ("backend", "command_line", "topologies"))
TESTS_DIR = ROOT / "tests"
OTHER_TEST_FOLDERS = {"fixtures", "harness", "scripts", "support"}
CATCH_ALLS = {"names", "limits", "constants", "common", "misc", "support"}
ERROR_MODULES = {"exceptions.py", "exc.py"}
HISTORY = re.compile(
    r"(?i:\b(?:stage|sprint|round|wave) ?[0-9]|decision #|amendment)"
    r"|§|\br[0-9]+:|\b[Cc]ard [A-Z]?[0-9]|\bK[0-9]+\b|\b[A-Z]-[A-Z]+-[0-9]+|\bD-[0-9]+|\(\)\."
)
BUILTIN_ERRORS = {
    name
    for name, value in vars(builtins).items()
    if isinstance(value, type) and issubclass(value, BaseException)
}


def _from_root(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _files(package: Path) -> list[Path]:
    found = (path for path in package.rglob("*") if path.is_file())
    return sorted(path for path in found if "__pycache__" not in path.parts)


def _modules() -> list[Path]:
    packaged = (path for package in PACKAGES for path in _files(package) if path.suffix == ".py")
    return [*sorted(ROOT.glob("*.py")), *packaged]


MODULES = _modules()
FACES = [module for module in MODULES if module.name == "__init__.py"]


@cache
def _parsed(module: Path) -> ast.Module:
    return ast.parse(module.read_text(encoding="utf-8"))


def _target_tree() -> set[str]:
    section = FORM_FILE.read_text(encoding="utf-8").split("\n## The Python\n", 1)[1]
    modules: set[str] = set()
    folders: list[str] = []
    for line in section.split("```", 2)[1].splitlines():
        if not line.strip():
            continue
        depth = (len(line) - len(line.lstrip())) // 2
        name = line.split()[0]
        del folders[depth:]
        if name.endswith("/"):
            folders.append(name.rstrip("/"))
        elif name.endswith(".py"):
            modules.add("/".join([*folders, name]))
    return modules


def _base_names(node: ast.ClassDef) -> set[str]:
    return {
        base.id if isinstance(base, ast.Name) else getattr(base, "attr", "") for base in node.bases
    }


def _classes() -> list[tuple[Path, ast.ClassDef]]:
    return [
        (module, node)
        for module in MODULES
        for node in ast.walk(_parsed(module))
        if isinstance(node, ast.ClassDef)
    ]


def _error_names(classes: list[tuple[Path, ast.ClassDef]]) -> set[str]:
    known = set(BUILTIN_ERRORS)
    while True:
        grown = known | {node.name for _, node in classes if _base_names(node) & known}
        if grown == known:
            return known
        known = grown


def _names_of_parts(module: Path) -> list[str]:
    return [part.removesuffix(".py") for part in module.relative_to(ROOT).parts]


def _is_submodule(face: Path, name: str) -> bool:
    return (face.parent / f"{name}.py").is_file() or (face.parent / name / "__init__.py").is_file()


def _stated_names(face: Path) -> list[str] | None:
    for node in _parsed(face).body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "__all__":
            return list(ast.literal_eval(node.value))
    return None


def _imports(face: Path) -> list[ast.Import | ast.ImportFrom]:
    return [node for node in _parsed(face).body if isinstance(node, ast.Import | ast.ImportFrom)]


def test_the_modules_of_the_app_are_those_of_its_form() -> None:
    target = _target_tree()
    actual = {_from_root(module) for module in MODULES}
    assert not target - actual, f"missing: {sorted(target - actual)}"
    assert not actual - target, f"not in the form: {sorted(actual - target)}"


def test_a_folder_of_tests_is_named_for_a_folder_of_the_app() -> None:
    folders = {path.parent.relative_to(TESTS_DIR) for path in TESTS_DIR.glob("*/**/test_*.py")}
    mirrored = [folder for folder in folders if folder.parts[0] not in OTHER_TEST_FOLDERS]
    assert [
        str(folder) for folder in mirrored if not (ROOT / folder / "__init__.py").is_file()
    ] == []


@pytest.mark.parametrize("package", PACKAGES, ids=_from_root)
def test_no_file_is_empty(package: Path) -> None:
    assert [_from_root(path) for path in _files(package) if not path.stat().st_size] == []


def test_errors_live_in_errors_modules() -> None:
    classes = _classes()
    errors = _error_names(classes)
    stray = [
        f"{_from_root(module)}: {node.name}"
        for module, node in classes
        if node.name in errors and module.name not in ERROR_MODULES
    ]
    assert stray == []


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_no_module_has_a_catch_all_name(module: Path) -> None:
    assert [name for name in _names_of_parts(module) if name.strip("_") in CATCH_ALLS] == []


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_no_module_is_underscored(module: Path) -> None:
    underscored = [name for name in _names_of_parts(module) if name.startswith("_")]
    assert [name for name in underscored if not name.startswith("__")] == []


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_a_module_opens_with_a_description(module: Path) -> None:
    assert ast.get_docstring(_parsed(module))


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_the_description_of_a_module_cites_no_history(module: Path) -> None:
    assert HISTORY.findall(ast.get_docstring(_parsed(module)) or "") == []


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_states_its_names(face: Path) -> None:
    assert _stated_names(face)


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_imports_its_names_unless_each_is_a_module_of_its_own(face: Path) -> None:
    stated = _stated_names(face) or []
    assert _imports(face) or all(_is_submodule(face, name) for name in stated)


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_hides_none_of_its_modules(face: Path) -> None:
    modules = {path.stem for path in face.parent.iterdir() if path != face}
    imported = {
        alias.asname or alias.name
        for node in _imports(face)
        if isinstance(node, ast.ImportFrom) and node.module
        for alias in node.names
    }
    assert sorted(imported & modules) == []
```

3. **`vulture_whitelist.py`**, its description. Old:

```python
"""Names vulture reports as unused that the code reaches in ways it cannot see (sprint 624).

Passed to vulture as a path beside the modules, so each line below counts as a use of its name
(https://github.com/jendrikseipp/vulture#whitelists). Never imported or run. `_` stands for any
object; vulture matches an attribute by its name only.

Each line names a name reached by name or by string, and says by what. Findings that nothing reaches
are not here: scripts/checks/dead_code_baseline.json holds them, one by one, and scripts/checks/check_dead_code.py
compares vulture's output with it (sprint 626).
"""
```

A card before this one may have broken these lines elsewhere; the words are these. New:

```python
"""Names vulture reports as unused that the code reaches in ways vulture cannot see.

`scripts/checks/check_dead_code.py` gives vulture this file beside the modules, so each line below
counts as a use of its name. It is never imported or run. `_` stands for any object, because vulture
knows an attribute by its name only.

A name stands here when a library, a string or a test reaches it; the check does not scan the tests.
A name that nothing reaches stands in `scripts/checks/dead_code_baseline.json`.
"""
```

4. The format, and the new file known to git:

```
uv run --project . ruff format tests/test_structure.py vulture_whitelist.py
git add tests/test_structure.py
```

### Content assertions

- Each test fails for what it forbids. The program makes a small app in a temporary folder and touches nothing else:

```
uv run --project . python - <<'PY'
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tests"))
import test_structure as structure

root = Path(tempfile.mkdtemp())
package = root / "backend"
structure.ROOT, structure.TESTS_DIR, structure.FORM_FILE = root, root / "tests", root / "form.md"
tree = "server.py   starts it\nbackend/    the server\n  runs/\n    graph.py\n  README.md\n"
structure.FORM_FILE.write_text(f"\n## The Python\n\n```\n{tree}```\n")
says = '"""Says."""\n'
(package / "runs").mkdir(parents=True)
(package / "runs" / "graph.py").write_text(says)
(root / "server.py").write_text(says)


def modules():
    return [*sorted(package.rglob("*.py")), root / "server.py"]


structure.MODULES = modules()
assert structure._target_tree() == {"server.py", "backend/runs/graph.py"}
structure.test_the_modules_of_the_app_are_those_of_its_form()
of_a_module = {
    "backend/_hidden.py": ("test_no_module_is_underscored", says),
    "backend/names.py": ("test_no_module_has_a_catch_all_name", says),
    "backend/bare.py": ("test_a_module_opens_with_a_description", "x = 1\n"),
    "backend/old.py": ("test_the_description_of_a_module_cites_no_history", '"""Sprint 12."""\n'),
    "backend/a/__init__.py": ("test_a_package_states_its_names", "from b import c\n"),
    "backend/b/__init__.py": (
        "test_a_package_imports_its_names_unless_each_is_a_module_of_its_own",
        '__all__ = ["c"]\n',
    ),
    "backend/runs/__init__.py": (
        "test_a_package_hides_none_of_its_modules",
        "from .graph import graph\n",
    ),
}
of_the_app = {
    "backend/new.py": ("test_the_modules_of_the_app_are_those_of_its_form", says),
    "backend/lost.py": ("test_errors_live_in_errors_modules", "class Lost(ValueError): ...\n"),
    "tests/old_folder/test_a.py": ("test_a_folder_of_tests_is_named_for_a_folder_of_the_app", says),
    "backend/empty.md": ("test_no_file_is_empty", ""),
}
for name, (test, text) in {**of_a_module, **of_the_app}.items():
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    structure.MODULES = modules()
    arguments = [path] if name in of_a_module else [package] if not text else []
    try:
        getattr(structure, test)(*arguments)
    except AssertionError:
        path.unlink()
        continue
    raise SystemExit(f"{test} passed {name}")
PY
```

- The form's tree holds as many modules as git: `sh -c 'test "$(uv run --project . python -c "import sys; sys.path.insert(0, \"tests\"); import test_structure; print(len(test_structure._target_tree()))")" -eq "$(git ls-files "*.py" | grep -cE "^(backend|command_line|topologies)/|^[^/]+\.py$")"'`
- The form is committed: `git -C ../substrate diff --quiet HEAD -- process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`

### Command exit codes

- `uv run --project . python -m pytest tests/test_structure.py -q -p no:cacheprovider` returns 0
- `uv run --project . ruff check tests/test_structure.py vulture_whitelist.py` returns 0
- `uv run --project . ruff format --check tests/test_structure.py vulture_whitelist.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_structure.py vulture_whitelist.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py`, run in `../substrate`, returns 0

## observation contract

None; the tests are the check.

## rules

- 12: the functions are those of substrate's `tests/test_structure.py`. The two files change for different reasons, each with its own form, and neither repository can import the other's tests.
- 14: one test for each rule, so that a failure names the rule and the module.

## done criteria

A module that the form does not name, or one that breaks a rule for files, fails a test by its name.

## notes

**What the test allows, and why.** `tests/` has five kinds of folder that no folder of the app answers to, or of file that is no test:

| Allowed | Why |
| --- | --- |
| `tests/harness/`, `tests/scripts/` | they test the harness and the scripts, which are no packages |
| tests in `tests/support/` and `tests/fixtures/`: `test_no_escape_guard.py`, `test_ci_topology_empty_turns.py`, `test_scripted_session_declaration.py` | each checks a helper or a fixture, and stands with what it checks |
| helpers beside the tests of one folder, such as `served_daemon.py` or `stub_runs.py` | `support/` is for what several folders share; the test reads only the folders of `test_*.py` |
| `conftest.py`, at the top and in a folder that has fixtures of its own | the form, "Tests" |
| at the top: this file, `test_substrate_import_boundary.py` and `test_no_attribution_ships.py` | they read the whole repository |

**What it does not ask.** The form says that the app's errors have no common base, so there is no test of one. `scripts/` and the harness's Python are placed by the form's tables, folder by folder, and are not compared.

The test of `vulture_whitelist.py` is the reason its description changes: it named two sprints.

The test was run on 2026-12-20 over the tree of `c8944615`, with the names of today's packages. It failed only for what an earlier card mends, for the two files of card 1111 and for that description. The program above ran over the small app, and every test failed as it should.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One new test and one description; the form's tree does not count (F4).

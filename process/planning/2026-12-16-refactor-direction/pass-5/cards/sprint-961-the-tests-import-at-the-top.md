---
id: 961
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 961 — the tests import at the top

*Committed in substrate-ui.*

## scope

Every import inside a function of a file under `tests/` stands at the top of that file. `tests/conftest.py` imports the server once its environment is set. No test does anything else than before.

## prerequisites

- 941–957 (the places and names of the files)
- 900 (the line `tests/**` of `ruff.toml`)
- 1003, which is built before this card (the install test no longer is the program it starts, so its imports can stand at the top)

## context_files

- `../standards/python-form.md`, rule 9
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "Searches"
- `tests/conftest.py`, as card 957 leaves it
- `ruff.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- An import brings in the same object as before. A private alias, such as `_json` or `_urlopen`, gives way to the name it stood for.
- `tests/conftest.py` still sets `SUBSTRATE_HOME`, `HOME`, `SUBSTRATE_TRACE_DIR` and `SUBSTRATE_BOOT_ID` before anything of the app is imported.
- An import written in a text that a test runs in another process is not touched.

## artifact contract

### Files created

- none

### Files modified

- by hand: `tests/conftest.py`
- by the program: every other file under `tests/` that ruff's `PLC0415` names. At `c8944615` they are 56 files with 164 imports; `tests/conftest.py`, with 11, is the 57th (the deck, S2)

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-961.txt"
test -s "${TMPDIR:-/tmp}/tests-before-961.txt"
```

2. **`tests/conftest.py`**. Old:

```python
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    import server
    from support.file_routes import Daemon
    from support.reread import Busy

```

New:

```python

import pytest

```

Old:

```python
os.environ["SUBSTRATE_BOOT_ID"] = "pytest"

```

New:

```python
os.environ["SUBSTRATE_BOOT_ID"] = "pytest"

import gen_demo_records  # noqa: E402
import server  # noqa: E402
from fixtures.workspace_builder import build_repo_workspace  # noqa: E402
from support.file_routes import Daemon, open_session  # noqa: E402
from support.reread import SCRIPT, Busy, frames_of_kind, record_frames, wait_for  # noqa: E402
from support.serving import call, serving  # noqa: E402
from topologies.session.session_records.run_lineage.run_record import ParentLink  # noqa: E402

```

Below `import os`, at the top, a new line:

```python
import asyncio
```

The fixture `app`. Old:

```python
def app(tmp_path: Path) -> "server.App":
    import server

    return server.App(tmp_path / "sessions")
```

New:

```python
def app(tmp_path: Path) -> server.App:
    return server.App(tmp_path / "sessions")
```

The fixture `daemon`. Old:

```python
def daemon(app: "server.App", tmp_path: Path) -> Iterator["Daemon"]:
    from support.file_routes import Daemon, open_session
    from support.serving import serving
    from fixtures.workspace_builder import build_repo_workspace

```

New:

```python
def daemon(app: server.App, tmp_path: Path) -> Iterator[Daemon]:
```

The fixture `busy`. Old:

```python
def busy(tmp_path_factory: pytest.TempPathFactory) -> Iterator["Busy"]:
    import server
    from support.reread import SCRIPT, Busy, record_frames, frames_of_kind, wait_for
    from topologies.session.session_records.run_lineage.run_record import ParentLink
    from support.serving import call, serving

```

New:

```python
def busy(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Busy]:
```

The fixture `_demo_records`. Old:

```python
    import asyncio
    from pathlib import Path

    import gen_demo_records

    asyncio.run(
```

New:

```python
    asyncio.run(
```

3. The other files. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
IMPORTS = (ast.Import, ast.ImportFrom)


def bound(node):
    module = getattr(node, "module", None)
    return {(module, alias.name, alias.asname) for alias in node.names}


def plain(node):
    renamed = {}
    for alias in node.names:
        if alias.asname and alias.asname.startswith("_"):
            renamed[alias.asname] = alias.name
            alias.asname = None
    return renamed


def statement(module, name, asname):
    alias = ast.alias(name, asname)
    return ast.unparse(ast.ImportFrom(module, [alias], 0) if module else ast.Import([alias]))


def uses_of(function, renamed):
    return {
        (node.lineno, node.col_offset, node.id, renamed[node.id])
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and node.id in renamed
    }


def rename(lines, uses):
    for number, start, old, new in sorted(uses, reverse=True):
        line = lines[number - 1].encode()
        end = start + len(old.encode())
        lines[number - 1] = (line[:start] + new.encode() + line[end:]).decode()


def hoisted(text):
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    heads = [node for node in tree.body if isinstance(node, IMPORTS)]
    definitions = [node.lineno for node in tree.body if isinstance(node, (*FUNCTIONS, ast.ClassDef))]
    top = max(
        (node for node in heads if not definitions or node.lineno < definitions[0]),
        key=lambda node: node.lineno,
    )
    known = {name for node in heads for name in bound(node)}
    inner, new, uses = [], [], set()
    for function in (node for node in ast.walk(tree) if isinstance(node, FUNCTIONS)):
        for node in ast.walk(function):
            if isinstance(node, IMPORTS) and node not in inner:
                uses |= uses_of(function, plain(node))
                inner.append(node)
                new += [name for name in sorted(bound(node), key=str) if name not in known]
                known |= bound(node)
    rename(lines, uses)
    for node in sorted(inner, key=lambda node: node.lineno, reverse=True):
        end = node.end_lineno
        while end < len(lines) and not lines[end].strip():
            end += 1
        lines[node.lineno - 1 : end] = []
    assert all(node.lineno > top.end_lineno for node in inner)
    lines[top.end_lineno : top.end_lineno] = [f"{statement(*name)}\n" for name in new]
    return "".join(lines)


found = subprocess.run(
    ["ruff", "check", "--isolated", "--select", "PLC0415", "--output-format", "concise", "tests"],
    capture_output=True,
    text=True,
)
paths = sorted({line.split(":")[0] for line in found.stdout.splitlines() if ": PLC0415" in line})
assert paths and "tests/conftest.py" not in paths, paths
for path in map(Path, paths):
    path.write_text(hoisted(path.read_text(encoding="utf-8")), encoding="utf-8")
print(len(paths), "files")
PY
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

An import that stood alone in a block would leave a file that does not parse, and the format that follows stops there and names it. None stands so at `c8944615`.

### Content assertions

- No function of a test imports: `uv run --project . ruff check --isolated --select PLC0415 tests` returns 0
- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-961.txt" -'
```

- Only imports, and the names that stood for a private alias, changed in the bodies: `uv run --project . ruff check --isolated --select F811,F821,F401 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The last command runs every test whose imports moved, and each of them takes the fixtures of `tests/conftest.py`.

## rules

- 9: imports sit at the top of the module. None of these files loads an optional dependency: `httpx`, `powerlaw`, `nolds`, `cmudict` and `river` stand in the app's lock, and no test passed over their absence.

## done criteria

Ruff finds no import inside a function under `tests/`.

## notes

The imports of `tests/conftest.py` come after the four variables, because the app reads its state root when it is imported. `# noqa: E402` marks them, as `tests/support/quit_lock_holder.py` does.

A search at `c8944615` found no import whose name the file already binds to something else at its top. `test_installed_substrate_boundary.py` has one name used twice, `ui`, and card 418 takes that import out.

The program asks the files at the time it runs, because earlier cards write some of them again. The count it prints may differ from 56.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One repeated change, and one file by hand: one concept.

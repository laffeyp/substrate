---
id: 971
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 971 — what the helpers of a test take has a type

*Committed in substrate-ui.*

## scope

An `Any` in the head of a function under `tests/` that repeats from file to file gets the type its code settles: the first message of a session, the topology a factory gives, the manifest it is given, pytest's own fixtures, what a stand-in takes and never reads, and arguments that are only handed on.

## prerequisites

- 941–957 (the places of the files)
- 961 (the imports stand at the top)
- 965, 969 (take copies out of the files)

## context_files

- `../standards/python-form.md`, rule 16
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "The types"
- `topologies/session/turn_execution/dispatcher.py`, `SessionTopologyFactory`
- `tests/support/registry_build.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only annotations and imports change. No line that runs does.
- pytest collects the same tests, by name.

## artifact contract

### Files created

- none

### Files modified

- by the program: every file under `tests/` with an `Any` that one of its rules settles. The deck lists what is left

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. What the tests do, without their annotations and imports, before anything changes. The same program compares it afterwards:

```
cat > "${TMPDIR:-/tmp}/bodies-971.py" <<'PY'
import ast
import subprocess
from pathlib import Path

files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
for path in files.stdout.splitlines():
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.arg):
            node.annotation = None
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.returns = None
    tree.body = [n for n in tree.body if not isinstance(n, (ast.Import, ast.ImportFrom))]
    print(path, ast.dump(tree))
PY
uv run --project . python "${TMPDIR:-/tmp}/bodies-971.py" > "${TMPDIR:-/tmp}/before-971.txt"
test -s "${TMPDIR:-/tmp}/before-971.txt"
```

2. The types. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

HOME = {
    "Iterator": "collections.abc",
    "Path": "pathlib",
    "SessionManifest": "topologies.session.session_management.session_catalog.manifest",
    "Topology": "substrate",
    "UserMessage": "topologies.session.events",
}
BY_NAME = {
    "first": "UserMessage | None",
    "first_turn_user_message": "UserMessage | None",
    "_manifest": "SessionManifest",
    "monkeypatch": "pytest.MonkeyPatch",
    "tmp_path": "Path",
}
SESSIONS = {"SessionTopology", "session_topology"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def is_any(annotation):
    return annotation is not None and ast.unparse(annotation) == "Any"


def own_nodes(function):
    waiting = list(function.body)
    while waiting:
        node = waiting.pop()
        yield node
        if not isinstance(node, (*FUNCTIONS, ast.Lambda, ast.ClassDef)):
            waiting += ast.iter_child_nodes(node)


def made_by(value):
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name):
        return "Topology" if value.func.id in SESSIONS else value.func.id
    return None


def given_back(function):
    nodes = list(own_nodes(function))
    yields = [node.value for node in nodes if isinstance(node, ast.Yield)]
    values = [node.value for node in nodes if isinstance(node, ast.Return) and node.value]
    if yields:
        return "Iterator[None]" if yields == [None] and not values else None
    if {made_by(value) for value in values} <= {"Topology", "UserMessage"}:
        return " | ".join(sorted({made_by(value) for value in values})) or None
    if len(values) == 1 and isinstance(values[0], ast.Tuple):
        place, session = values[0].elts
        if ast.unparse(place) == "workspace" and made_by(session) == "Topology":
            return "tuple[Path, Topology]"
    return None


def is_read(function, name):
    return any(isinstance(node, ast.Name) and node.id == name for node in ast.walk(function))


def types(function):
    given = function.args
    for argument in (given.vararg, given.kwarg):
        if argument and is_any(argument.annotation):
            yield argument.annotation, "object"
    for argument in [*given.posonlyargs, *given.args, *given.kwonlyargs]:
        if is_any(argument.annotation):
            if argument.arg in BY_NAME:
                yield argument.annotation, BY_NAME[argument.arg]
            elif not is_read(function, argument.arg):
                yield argument.annotation, "object"
    if is_any(function.returns) and (answer := given_back(function)):
        yield function.returns, answer


def rewritten(text):
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    edits = [edit for f in ast.walk(tree) if isinstance(f, FUNCTIONS) for edit in types(f)]
    if not edits:
        return text
    for node, new in sorted(edits, key=lambda e: (e[0].lineno, e[0].col_offset), reverse=True):
        line = lines[node.lineno - 1].encode()
        start, end = node.col_offset, node.end_col_offset
        lines[node.lineno - 1] = (line[:start] + new.encode() + line[end:]).decode()
    words = {n.id for _, new in edits for n in ast.walk(ast.parse(new)) if isinstance(n, ast.Name)}
    heads = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    known = {alias.asname or alias.name for n in heads for alias in n.names}
    new = [f"from {HOME[word]} import {word}\n" for word in sorted(words - known) if word in HOME]
    if "pytest" in words - known:
        new.append("import pytest\n")
    lines[heads[-1].end_lineno : heads[-1].end_lineno] = new
    return "".join(lines)


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
changed = 0
for path in map(Path, files.stdout.splitlines()):
    old = path.read_text(encoding="utf-8")
    if (new := rewritten(old)) != old:
        path.write_text(new, encoding="utf-8")
        changed += 1
print(changed, "files")
PY
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

### Content assertions

- Nothing but annotations and imports changed:

```
bash -c 'uv run --project . python "${TMPDIR:-/tmp}/bodies-971.py" | cmp "${TMPDIR:-/tmp}/before-971.txt" -'
```

- **No `Any` of these kinds is left:** the program of step 2, run again, prints `0 files`.
- No session's factory gives `Any` any more: `sh -c '! git grep -nE "first(_turn_user_message)?: Any" -- "tests/*.py"'`
- Every name an annotation uses is imported: `uv run --project . ruff check --isolated --select F821,F811,F401 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no line that runs, and the first assertion proves it. So the tests are collected and not run.

## rules

- 16: a type says what the data is. `object` says that a function does nothing with what it is given.

## done criteria

An `Any` in the head of a test's function is one a reader must settle in that file.

## notes

`npm run build` gives mypy `server.py`, `backend`, `topologies` and `command_line`, and no test. So no type checker reads these annotations. Each rule gives a type that the code itself shows: a factory is a `SessionTopologyFactory`, whose second argument is a message or `None`.

Arguments that are handed on, `**settings` and its kind, are `object`, because each key has a type of its own.

What is left needs a reader: a stand-in whose answer is compared with the app's, a table of cases, a driver that several classes stand for. The deck lists the files, and `ANN401` stays set aside for `tests/` until they are done.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Annotations only, one concept.

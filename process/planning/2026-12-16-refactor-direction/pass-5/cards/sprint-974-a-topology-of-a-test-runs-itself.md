---
id: 974
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 974 — a topology of a test runs itself

*Committed in substrate-ui.*

## scope

A test that only runs a topology does it with `Topology.run`. `Runtime(...).run(topology)`, the deprecated way to run one, is left in the four tests that reach the Runtime while it runs.

## prerequisites

- 941–957 (the places of the files)
- 961 to 972 (change the files; 962 makes a later turn a `resume_with`, which the program looks for)
- 1003, which is built before 961 (writes `installed_substrate_probe.py`, whose topology runs itself already)

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/docs/api.md`, "`Topology`" and "`Runtime`"
- `../substrate/src/substrate/topology/topology.py`, `run` and `resume`
- `tests/support/session_turns.py`, `tests/command_line/session_records.py`
- the four tests that stay, under "Files that keep their Runtime"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and no assertion changes.
- Each run gets the record root, the `name` and the options it had. `Topology.run` makes the same `Runtime` with them and calls its `run`, so the record is the same.
- A name that a test gives its `Runtime` goes only when the test does nothing with it but `run` and `resume_with`.

## artifact contract

### Files created

- none

### Files modified

- by the program: the tests that hold such a call. At `c8944615` there are 108 calls in 67 files. Four stay, and card 1003 has rewritten the one of `test_installed_substrate_boundary.py`; 103 in 65 files are left to change, 18 of them on a name

### Files that keep their Runtime

Each holds one such call, and needs the Runtime while the run goes on:

| File | What it does with it |
| --- | --- |
| `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py`, the first test | `start_producer` |
| `tests/topologies/session/test_interrupt_end_to_end.py` | `is_running`, `live_instances`, `start_producer` |
| `tests/topologies/session/test_reply_and_return.py`, the hard interrupt during a tool | `live_instances`, `cancel_producer` |
| `tests/topologies/session/test_session_topology_failure_modes.py`, the interrupt and the resume | `live_instances`, `cancel_producer` |

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-974.txt"
test -s "${TMPDIR:-/tmp}/tests-before-974.txt"
```

2. The calls. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
PLAIN = (ast.Name, ast.Attribute, ast.Call)


def above(tree):
    return {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}


def is_runtime(node):
    return isinstance(node, ast.Call) and ast.unparse(node.func) == "Runtime"


def called_on(node, parents, names):
    method = parents[node]
    call = parents[method]
    is_call = isinstance(method, ast.Attribute) and isinstance(call, ast.Call) and call.func is method
    return call if is_call and method.attr in names else None


def calls_of_a_name(assignment, parents):
    scope = assignment
    while not isinstance(scope, FUNCTIONS):
        scope = parents[scope]
    (target,) = assignment.targets
    uses = [node for node in ast.walk(scope) if isinstance(node, ast.Name) and node.id == target.id]
    assert [node for node in uses if isinstance(node.ctx, ast.Store)] == [target], scope.name
    return [called_on(node, parents, {"run", "resume_with"}) for node in uses if node is not target]


def replaced(made, parents):
    if call := called_on(made, parents, {"run"}):
        return [call]
    if not isinstance(parents[made], ast.Assign):
        return []
    calls = calls_of_a_name(parents[made], parents)
    if None in calls or "run" not in {call.func.attr for call in calls}:
        return []
    return calls


def new_call(text, made, call):
    def written(node):
        return ast.get_source_segment(text, node)

    topology, *initial = call.args
    receiver = written(topology) if isinstance(topology, PLAIN) else f"({written(topology)})"
    (root,) = [*made.args, *(one.value for one in made.keywords if one.arg == "record_root")]
    options = [written(one) for one in made.keywords if one.arg != "record_root"]
    method = "run"
    if call.func.attr == "resume_with":
        options.remove("persistent=True")
        method = "resume"
    given = [written(node) for node in (root, *initial, *call.keywords)]
    return f"{receiver}.{method}({', '.join([*given, *options])})"


def rewritten(text):
    tree = ast.parse(text)
    parents = above(tree)
    lines = text.encode().splitlines(keepends=True)
    starts = [sum(map(len, lines[:number])) for number in range(len(lines) + 1)]
    changes = []
    for made in filter(is_runtime, ast.walk(tree)):
        calls = replaced(made, parents)
        for call in calls:
            start = starts[call.lineno - 1] + call.col_offset
            end = starts[call.end_lineno - 1] + call.end_col_offset
            changes.append((start, end, new_call(text, made, call).encode()))
        if calls and isinstance(parents[made], ast.Assign):
            statement = parents[made]
            changes.append((starts[statement.lineno - 1], starts[statement.end_lineno], b""))
    source = text.encode()
    for start, end, new in sorted(changes, reverse=True):
        source = source[:start] + new + source[end:]
    return source.decode()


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

What it makes of `tests/support/session_turns.py`. Old:

```python
    rt = Runtime(root, persistent=True)
    if turn_index == 0:
        asyncio.run(rt.run(topo, name="session"))
    else:
        asyncio.run(rt.resume_with(topo, Initial(SESSION_INPUT, um)))
```

New:

```python
    if turn_index == 0:
        asyncio.run(topo.run(root, name="session", persistent=True))
    else:
        asyncio.run(topo.resume(root, Initial(SESSION_INPUT, um)))
```

### Content assertions

- **A Runtime runs a topology in the four tests and nowhere else:**

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

SESSION = "tests/topologies/session"
HOLDERS = [
    f"{SESSION}/prompt_assembly/test_prompt_fragment_interrupt.py",
    f"{SESSION}/test_interrupt_end_to_end.py",
    f"{SESSION}/test_reply_and_return.py",
    f"{SESSION}/test_session_topology_failure_modes.py",
]


def is_runtime(node):
    return isinstance(node, ast.Call) and ast.unparse(node.func) == "Runtime"


def runs(tree):
    names = {
        target.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign) and is_runtime(node.value)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "run":
            holder = node.func.value
            if is_runtime(holder) or getattr(holder, "id", None) in names:
                yield node


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
left = [
    path
    for path in files.stdout.splitlines()
    for _ in runs(ast.parse(Path(path).read_text(encoding="utf-8")))
]
assert left == HOLDERS, left
PY
```

- The same tests are collected, by name, those with a live model among them:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-974.txt" -'
```

- `uv run --project . ruff check --isolated --select F811,F821,F401,F841 tests` returns 0
- No pinned stream or record changed: `git diff HEAD --quiet -- tests/fixtures` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/command_line -k "not real_model" -q -p no:cacheprovider'` returns 0
- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly tests/topologies/session/views -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. The last two commands run every test that changed, and those that start their turns through the two helpers. The tests with a live model are collected here and run at the close of the pass.

## rules

- 12: `Topology.run` and `Topology.resume` exist, and make the Runtime.
- 21: a test runs a topology as its caller does.

## done criteria

No test runs a topology through a `Runtime` it does not need while the run goes on.

## notes

`docs/api.md` of substrate: "Deprecated: `await runtime.run(topology, name=None)` as the way to run a topology; use `Topology.run`", and of the Runtime: "Code makes one itself to reach a run while it goes on."

Where one name ran the first turn and resumed the others, both go to the topology. `Topology.resume` always runs persistent, so `persistent=True` falls away there. The program stops if it finds another value.

`Runtime(root, persistent=True).resume_with(topology, initial)`, written in one expression, is no deprecated form and stays.

Cards 1003, 1012 and 1016 write tests of their own, and theirs run in the same form.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One repeated change by program: one concept.

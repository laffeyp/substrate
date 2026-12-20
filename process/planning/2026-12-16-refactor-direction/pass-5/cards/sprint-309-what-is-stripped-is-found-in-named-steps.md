---
id: 309
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 309 — what is stripped is found in named steps

## scope

`scripts/strip_comments.py` walks the blocks of a module in one function, groups the comments at the top of a file before it decides on them, and finds the texts and the comments it removes in a function each. `tests/scripts/test_strip_comments.py` checks one behavior in each test. What the script removes, prints and returns stays.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/strip_comments.py`
- `tests/scripts/test_strip_comments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For every file, the text that is left is the same, and a file the script stops at with an error, it still stops at.
- `strip_comments.py FILE...` and `strip_comments.py --check [FILE...]` stay, with their lines and exit codes. Both repositories' hooks run the script by this path.
- `LEFT_ALONE`, `DIRECTIVE`, `LICENCE` and the block that opens with `NOTE:` stay.

## artifact contract

### Files created

- none

### Files modified

- `scripts/strip_comments.py`
- `tests/scripts/test_strip_comments.py`

### Edits

1. **`scripts/strip_comments.py`**, the imports. Old:

```python
import tokenize
from pathlib import Path
```

New:

```python
import tokenize
from collections.abc import Iterator
from itertools import groupby
from pathlib import Path
```

2. Old:

```python
DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def is_text(
```

New:

```python
DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


class Block:
    def __init__(self, owner: ast.AST, field: str, statements: list[ast.stmt]) -> None:
        self._owner = owner
        self._field = field
        self._statements = statements

    @property
    def owner(self) -> ast.AST:
        return self._owner

    @property
    def field(self) -> str:
        return self._field

    @property
    def statements(self) -> list[ast.stmt]:
        return self._statements


class RemovableText:
    def __init__(self, node: ast.stmt, *, fills_its_block: bool) -> None:
        self._node = node
        self._fills_its_block = fills_its_block

    @property
    def node(self) -> ast.stmt:
        return self._node

    @property
    def fills_its_block(self) -> bool:
        return self._fills_its_block


def is_text(
```

3. The functions `removable_texts`, `meaning` and `top_comment_lines`, whole. New:

```python
def blocks(tree: ast.Module) -> list[Block]:
    return [
        Block(owner, field, statements)
        for owner in ast.walk(tree)
        for field in ("body", "orelse", "finalbody")
        if isinstance(statements := getattr(owner, field, None), list) and statements
    ]


def opens_with_a_kept_text(block: Block) -> bool:
    return (
        block.field == "body"
        and is_text(block.statements[0])
        and isinstance(block.owner, DOCUMENTED)
        and (isinstance(block.owner, ast.Module) or is_program_text(block.owner))
    )


def removable_texts(tree: ast.Module) -> list[RemovableText]:
    found = []
    for block in blocks(tree):
        holds_code = not all(is_text(node) for node in block.statements)
        first_removable = 1 if opens_with_a_kept_text(block) else 0
        found += [
            RemovableText(node, fills_its_block=not holds_code and node is block.statements[0])
            for node in block.statements[first_removable:]
            if is_text(node)
        ]
    return found


def meaning(source: str) -> str:
    tree = ast.parse(source)
    texts = {id(text.node) for text in removable_texts(tree)}
    for block in blocks(tree):
        kept = [node for node in block.statements if id(node) not in texts]
        setattr(block.owner, block.field, kept or [ast.Pass()])
    return ast.dump(tree)


def is_licence(line: str) -> bool:
    return bool(LICENCE.match(line)) or line.startswith("#!")


def comment_runs(lines: list[str], before: int) -> list[list[int]]:
    numbers = range(1, before)
    grouped = groupby(numbers, key=lambda number: lines[number - 1].strip().startswith("#"))
    return [list(run) for are_comments, run in grouped if are_comments]


def opens_with_code(tree: ast.Module) -> bool:
    if not tree.body:
        return False
    first = tree.body[0]
    return not isinstance(first, (ast.Import, ast.ImportFrom)) and not is_text(first)


def top_comment_lines(lines: list[str], tree: ast.Module) -> set[int]:
    first = tree.body[0].lineno if tree.body else len(lines) + 1
    kept: set[int] = set()
    for run in comment_runs(lines, before=first):
        licence = [number for number in run if is_licence(lines[number - 1])]
        is_about_the_code = run[-1] == first - 1 and opens_with_code(tree)
        is_described = any(not LICENCE.match(lines[number - 1]) for number in kept)
        if licence == run or not (is_about_the_code or is_described):
            kept.update(run)
        elif run[0] == 1:
            kept.update(licence)
    return kept
```

4. `strip_python`, whole. New:

```python
def removable_comments(source: str, kept: set[int]) -> Iterator[tokenize.TokenInfo]:
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT or token.start[0] in kept:
            continue
        if not DIRECTIVE.match(token.string):
            yield token


def strip_python(source: str) -> str:
    tree = ast.parse(source)
    lines = source.split("\n")
    kept = top_comment_lines(lines, tree) | script_metadata_lines(lines) | note_lines(lines)
    gone: set[int] = set()
    passed: set[int] = set()
    for text in removable_texts(tree):
        node = text.node
        gone.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
        if text.fills_its_block:
            gone.discard(node.lineno)
            passed.add(node.lineno)
            lines[node.lineno - 1] = lines[node.lineno - 1][: node.col_offset] + "pass"
    for comment in removable_comments(source, kept):
        number, column = comment.start
        code = comment.line[:column].rstrip()
        if not code:
            gone.add(number)
        elif number not in gone | passed:
            lines[number - 1] = code
    stripped = "\n".join(line for number, line in enumerate(lines, 1) if number not in gone)
    if meaning(stripped) != meaning(source):
        raise ValueError("removing the comments would change the code")
    return stripped
```

5. `main`, whole. New:

```python
def chosen_files(names: list[str]) -> list[Path]:
    readable = SCRIPT_SUFFIXES | {".py"}
    return [
        Path(name)
        for name in names
        if not LEFT_ALONE.search(name) and Path(name).suffix in readable
    ]


def strip_each(texts: dict[Path, str]) -> dict[Path, str]:
    done = strip_scripts({p: text for p, text in texts.items() if p.suffix in SCRIPT_SUFFIXES})
    for path, text in texts.items():
        if path.suffix == ".py":
            try:
                done[path] = strip_python(text)
            except (ValueError, SyntaxError) as error:
                raise SystemExit(f"{path}: {error}") from error
    return done


def main(arguments: list[str]) -> int:
    is_checking = arguments[:1] == ["--check"]
    names = arguments[is_checking:] or (tracked_files() if is_checking else [])
    texts = {path: path.read_text(encoding="utf-8") for path in chosen_files(names)}
    done = strip_each(texts)
    changed = [path for path, text in done.items() if text != texts[path]]
    for path in changed:
        if is_checking:
            print(f"{path}: holds a comment below the top of the file")
        else:
            path.write_text(done[path], encoding="utf-8")
    return 1 if is_checking and changed else 0
```

6. **`tests/scripts/test_strip_comments.py`**. The texts at the top and `_strip` stay. The first test, whole, becomes three. Old:

```python
def test_python_keeps_its_top_its_help_and_its_code(tmp_path: Path) -> None:
    file = tmp_path / "part.py"
    file.write_text(PYTHON)
    assert _strip(tmp_path, "--check", "part.py").returncode == 1
    assert _strip(tmp_path, "part.py").returncode == 0
    assert file.read_text() == PYTHON_LEFT
    assert _strip(tmp_path, "--check", "part.py").returncode == 0
```

New:

```python
def test_python_keeps_its_top_its_help_and_its_code(tmp_path: Path) -> None:
    file = tmp_path / "part.py"
    file.write_text(PYTHON)

    assert _strip(tmp_path, "part.py").returncode == 0

    assert file.read_text() == PYTHON_LEFT


def test_a_check_names_the_file_that_holds_a_comment_and_leaves_it(tmp_path: Path) -> None:
    file = tmp_path / "part.py"
    file.write_text(PYTHON)

    checked = _strip(tmp_path, "--check", "part.py")

    assert checked.returncode == 1
    assert checked.stdout == "part.py: holds a comment below the top of the file\n"
    assert file.read_text() == PYTHON


def test_a_check_passes_a_stripped_file(tmp_path: Path) -> None:
    (tmp_path / "part.py").write_text(PYTHON_LEFT)

    assert _strip(tmp_path, "--check", "part.py").returncode == 0
```

7. The format: `uv run --locked --extra dev --python 3.12 ruff format scripts/strip_comments.py tests/scripts/test_strip_comments.py`.

### Content assertions

- For every tracked Python file of both repositories, the script as it was and the script as it is leave the same text, and for texts made up of the comments a file may open with:

```
sh -c 'git show HEAD:scripts/strip_comments.py > /tmp/strip_before_309.py' && uv run --locked --extra dev --python 3.12 python -c '
import itertools, runpy, subprocess
from pathlib import Path
before = runpy.run_path("/tmp/strip_before_309.py")["strip_python"]
after = runpy.run_path("scripts/strip_comments.py")["strip_python"]
def tried(strip, text):
    try:
        return strip(text)
    except (ValueError, SyntaxError) as error:
        return repr(error)
texts = []
for root in (Path("."), Path("../substrate-ui")):
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "*.py"], capture_output=True, text=True, check=True)
    texts += [(root / name).read_text(encoding="utf-8") for name in listed.stdout.split(chr(0)) if name and (root / name).is_file()]
pieces = ["#!/bin/env python", "# SPDX-License-Identifier: X", "# a note", "", "\"\"\"Text.\"\"\"", "import os", "X = 1  # why", "# NOTE: kept", "def f():\n    \"\"\"Says.\"\"\""]
texts += ["\n".join(chosen) + "\n" for size in range(1, 5) for chosen in itertools.product(pieces, repeat=size)]
two_on_a_line = "def f():\n    \"a\"; \"b\"\n"
assert "IndentationError" in tried(before, two_on_a_line)
texts.append(two_on_a_line)
different = [text for text in texts if tried(before, text) != tried(after, text)]
assert len(texts) > 7380 and not different, different[:1]
'
```

- `rm /tmp/strip_before_309.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/strip_comments.py tests/scripts/test_strip_comments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/strip_comments.py tests/scripts/test_strip_comments.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_strip_comments.py tests/scripts/test_format_staged.py` returns 0

## observation contract

None; the card changes no behavior. The first assertion compares the two versions on both repositories' files.

## rules

- 12: `blocks` is the one walk over the statements of a tree, where `removable_texts` and `meaning` each had it; `groupby` groups the comments.
- 14: a run of comments is found, then judged. The old function did both in one loop of 26 lines, with a list it filled and emptied.
- 16: a text to remove is a `RemovableText`, where it was a pair of a node and a truth value.
- 21: three tests, each with its setup, its act and its result. The four assertions of the old one are in them.

## done criteria

Each rule on what is kept at the top of a file is one named line of `top_comment_lines`.

## notes

E5 correction, 2026-12-20: the first stop found two new NamedTuples without visible constructors. `Block` and `RemovableText` now have explicit constructors and read-only properties. `strip_python` reads the latter's named fields instead of unpacking it; no other tuple operation or value comparison is used. The existing full before/after comparison still checks the script's exact behavior.

Three details of the old loop are kept. A run counts as a description of the code under it only when no blank line stands between them, and only when that code is neither an import nor a text. A `#!` line counts as licence for itself, and as a description for the runs after it. Where a docstring was the whole of a body and `pass` took its place, a comment after it leaves the `pass` alone.

`passed` holds the lines that became `pass`, where the old code asked whether a line reads `pass` and nothing more. Only a line that had become `pass` could read so and hold a comment, so both questions pick the same lines.

The line that becomes `pass` is taken out of `gone` at once, as today, and not after the loop. Where a body is two strings on one line, the second puts the line back, nothing is left of the body, and the script stops with the error it gives today. The first assertion tries that text.

The functions not named here were read and break no rule.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] A script and its test, one concept.

---
id: 310
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 310 — a TypeScript comment has a type

## scope

In `scripts/wrap_comments.py` a comment the TypeScript reader finds is a `Comment`, and `wrap_typescript(text, comments)` wraps the comments it is given. The caller leaves out the ones after code when moving them would change the code, where a truth value `lift` said so. The test imports the script from `scripts`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/wrap_comments.py`
- `scripts/typescript_comments.cjs`, whose output the types describe
- `scripts/format_staged.sh`, which runs the script for both repositories
- `tests/scripts/test_wrap_typescript.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For every file, the text written is the same, and a file that cannot be wrapped without changing its code is named on stderr and left as it is.
- The arguments and exit codes of the script stay. The hooks of both repositories run it through `format_staged.sh`, with substrate's own environment, which holds msgspec.

## artifact contract

### Files created

- none

### Files modified

- `scripts/wrap_comments.py`
- `scripts/typescript_comments.cjs`, its comments alone
- `tests/scripts/test_wrap_typescript.py`

### Edits

1. **`scripts/wrap_comments.py`**, the imports. Old:

```python
import unicodedata
from pathlib import Path
from typing import Any

LIMIT = 100
```

New:

```python
import unicodedata
from collections.abc import Iterable
from pathlib import Path

from msgspec import Struct, convert, field

LIMIT = 100
```

2. After `TYPESCRIPT_READER`. Old:

```python
TYPESCRIPT_READER = Path(__file__).with_name("typescript_comments.cjs")
```

New:

```python
TYPESCRIPT_READER = Path(__file__).with_name("typescript_comments.cjs")


class Comment(Struct, frozen=True):
    first: int
    last: int
    column: int
    is_block: bool = field(name="block")
    before: str
    after: str

    @property
    def is_markup(self) -> bool:
        return self.is_block and self.before == "{" and self.after == "}"

    @property
    def follows_code(self) -> bool:
        return bool(self.before) and not self.is_markup


class CommentedCode(Struct, frozen=True):
    comments: list[Comment]
    code: str


class Change:
    def __init__(self, first: int, last: int, lines: list[str]) -> None:
        self._first = first
        self._last = last
        self._lines = lines

    @property
    def first(self) -> int:
        return self._first

    @property
    def last(self) -> int:
        return self._last

    @property
    def lines(self) -> list[str]:
        return self._lines
```

3. From `def read_typescript(` to the line before `def files_with_long_lines(`, the four functions become:

```python
def read_typescript(texts: dict[Path, str]) -> dict[Path, CommentedCode]:
    result = subprocess.run(
        ["node", str(TYPESCRIPT_READER)],
        input=json.dumps([{"name": path.name, "text": text} for path, text in texts.items()]),
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise SystemExit(result.stderr)
    found = convert(json.loads(result.stdout), list[CommentedCode])
    return dict(zip(texts, found, strict=True))


def typescript_words(text: str, comments: list[Comment]) -> list[str]:
    lines = text.split("\n")
    words: list[str] = []
    for comment in comments:
        rows = lines[comment.first - 1 : comment.last]
        rows[0] = rows[0][comment.column :]
        for row in rows:
            words += (
                re.sub(r"^ *(///?|/\*\*?|\*(?!/))", "", row)
                .replace("*/}", " ")
                .replace("*/", " ")
                .split()
            )
    return sorted(words)


def may_move(comment: Comment, lines: list[str]) -> bool:
    is_before_code = bool(comment.after) and not comment.is_markup
    said = lines[comment.first - 1][comment.column :]
    return not is_before_code and not TYPESCRIPT_DIRECTIVE.match(said)


def lifted_comments(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    for comment in comments:
        row = lines[comment.first - 1]
        if comment.first == comment.last and width(row) > LIMIT:
            indent = " " * len(lead_of(row, SPACES))
            pattern = BLOCK_LEAD if comment.is_block else LINE_LEAD
            wrapped = wrap_region([indent + row[comment.column :]], pattern)
            yield Change(
                comment.first, comment.last, [*wrapped, row[: comment.column].rstrip()]
            )


def wrapped_blocks(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    for comment in comments:
        rows = lines[comment.first - 1 : comment.last]
        yield Change(comment.first, comment.last, wrap_region(rows, BLOCK_LEAD))


def wrapped_runs(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    runs: list[list[int]] = []
    for comment in comments:
        if runs and runs[-1][-1] == comment.first - 1:
            runs[-1].append(comment.first)
        else:
            runs.append([comment.first])
    for run in runs:
        rows = lines[run[0] - 1 : run[-1]]
        yield Change(run[0], run[-1], wrap_region(rows, LINE_LEAD))


def wrap_typescript(text: str, comments: list[Comment]) -> str:
    lines = text.split("\n")
    in_order = sorted(comments, key=lambda comment: (comment.first, comment.column))
    movable = [comment for comment in in_order if may_move(comment, lines)]
    own_line = own_line_comments(movable)
    changes = [
        *lifted_comments(lines, [comment for comment in movable if comment.follows_code]),
        *wrapped_blocks(lines, [comment for comment in own_line if comment.is_block]),
        *wrapped_runs(lines, [comment for comment in own_line if not comment.is_block]),
    ]
    for change in sorted(changes, key=lambda change: change.first, reverse=True):
        lines[change.first - 1 : change.last] = change.lines
    return "\n".join(lines)


def own_line_comments(comments: list[Comment]) -> list[Comment]:
    return [comment for comment in comments if not comment.follows_code]


def says_the_same(before: CommentedCode, text: str, after: CommentedCode, wrapped: str) -> bool:
    return after.code == before.code and typescript_words(
        wrapped, after.comments
    ) == typescript_words(text, before.comments)


def wrap_typescript_files(paths: list[Path]) -> None:
    texts = {path: path.read_text(encoding="utf-8") for path in paths}
    long = {
        path: text
        for path, text in texts.items()
        if any(width(row) > LIMIT for row in text.split("\n"))
    }
    if not long:
        return
    before = read_typescript(long)
    waiting = list(long)
    for chosen in (list, own_line_comments):
        wrapped = {
            path: wrap_typescript(long[path], chosen(before[path].comments)) for path in waiting
        }
        after = read_typescript(wrapped)
        waiting = []
        for path, text in wrapped.items():
            if not says_the_same(before[path], long[path], after[path], text):
                waiting.append(path)
            elif text != long[path]:
                path.write_text(text, encoding="utf-8")
    for path in waiting:
        print(f"wrap_comments: {path}: left as it is", file=sys.stderr)


```

4. **`scripts/typescript_comments.cjs`**. The two comments below the top go into the description. Old:

```js
// column, kind, the code before and after it on its lines) and its code compiled without them.
// Run by wrap_comments.py from the folder whose node_modules holds TypeScript.
```

New:

```js
// column, kind, the code before and after it on its lines) and its code compiled without them.
// Text between JSX tags is content: what looks like a comment there is words on the page. Lines end at
// \n alone, as the caller splits them; TypeScript's own count also ends one at U+2028.
// Run by wrap_comments.py from the folder whose node_modules holds TypeScript.
```

These two lines go:

```js
    // Text between JSX tags is content: what looks like a comment there is words on the page.
```

```js
  // Lines end at \n alone, as the caller splits them; TypeScript's own count also ends one at U+2028.
```

5. **`tests/scripts/test_wrap_typescript.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that long TypeScript comments wrap, and that code and directives stay as they are."""

import re

import pytest

from scripts.wrap_comments import Comment, own_line_comments, wrap_typescript

WORDS = " ".join(["word"] * 25)
AFTER_CODE = f"  const value = 1; // {WORDS}"


def _comments(text):
    lines = text.split("\n")
    found = []
    for match in re.finditer(r"/\*.*?\*/|//[^\n]*", text, flags=re.S):
        first = text.count("\n", 0, match.start())
        last = text.count("\n", 0, match.end())
        column = match.start() - (text.rfind("\n", 0, match.start()) + 1)
        end = match.end() - (text.rfind("\n", 0, match.end()) + 1)
        found.append(
            Comment(
                first=first + 1,
                last=last + 1,
                column=column,
                is_block=match.group().startswith("/*"),
                before=lines[first][:column].strip(),
                after=lines[last][end:].strip(),
            )
        )
    return found


def _wrap(text):
    return wrap_typescript(text, _comments(text)).split("\n")


@pytest.mark.parametrize(
    ("comment", "second"),
    [
        (f"  // {WORDS}", "  // word"),
        (f"  /** {WORDS} */", "   * word"),
        (f"  // - {WORDS}", "  //   word"),
        (f"  {{/* {WORDS} */}}", "    * word"),
    ],
)
def test_a_long_comment_wraps_under_its_own_mark(comment, second):
    lines = _wrap(comment)

    assert all(len(line) <= 100 for line in lines)
    assert lines[1].startswith(second)


def test_a_long_comment_after_code_moves_above_it():
    lines = _wrap(AFTER_CODE)

    assert lines[-1] == "  const value = 1;"
    assert all(line.startswith("  // ") for line in lines[:-1])


def test_a_comment_after_code_that_is_left_out_stays_where_it_is():
    chosen = own_line_comments(_comments(AFTER_CODE))

    assert wrap_typescript(AFTER_CODE, chosen) == AFTER_CODE


def test_a_directive_stays_on_its_line():
    directive = f"// eslint-disable-next-line complexity -- {WORDS}"

    assert _wrap(directive) == [directive]
```

6. The format: `uv run --locked --extra dev --python 3.12 ruff format scripts/wrap_comments.py tests/scripts/test_wrap_typescript.py`.

### Content assertions

- `sh -c '! grep -nE "\blift\b|\bAny\b" scripts/wrap_comments.py'`
- `sh -c 'test "$(grep -cE "^ +//" scripts/typescript_comments.cjs)" -eq 0'`
- For the app's TypeScript files, narrowed to 60 columns so that most hold a long comment, the script as it was and as it is write the same text and name the same files:

```
sh -c 'B=$(mktemp -d); U="$(cd ../substrate-ui && pwd)"; S="$PWD";
  mkdir "$B/old" "$B/new" "$B/was";
  git show HEAD:scripts/wrap_comments.py | sed "s/^LIMIT = 100/LIMIT = 60/" > "$B/was/wrap_comments.py";
  git show HEAD:scripts/typescript_comments.cjs > "$B/was/typescript_comments.cjs";
  mkdir "$B/now"; sed "s/^LIMIT = 100/LIMIT = 60/" scripts/wrap_comments.py > "$B/now/wrap_comments.py";
  cp scripts/typescript_comments.cjs "$B/now/";
  for side in old new; do
    cp "$U/package.json" "$B/$side/"; ln -s "$U/node_modules" "$B/$side/node_modules";
    (cd "$U" && git ls-files "harness/library/*.ts" "web/views/*.tsx" "electron/**/*.ts") | while read -r f; do
      [ -f "$U/$f" ] && cp "$U/$f" "$B/$side/$(echo "$f" | tr / _)"; done; done;
  (cd "$B/old" && "$S/.venv/bin/python" "$B/was/wrap_comments.py" *.ts *.tsx 2> "$B/old.txt");
  (cd "$B/new" && "$S/.venv/bin/python" "$B/now/wrap_comments.py" *.ts *.tsx 2> "$B/new.txt");
  diff -r -x node_modules "$B/old" "$B/new" && diff "$B/old.txt" "$B/new.txt" && test "$(ls "$B/new" | wc -l)" -gt 20'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/wrap_comments.py tests/scripts/test_wrap_typescript.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,E722,BLE001,S110 scripts/wrap_comments.py tests/scripts/test_wrap_typescript.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/wrap_comments.py tests/scripts/test_wrap_typescript.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_wrap_typescript.py tests/scripts/test_format_staged.py` returns 0

## observation contract

None; the card changes no behavior. The third assertion compares the two versions on the app's own files.

## rules

- 14: `lift` switched the function between two jobs. The function now does one, and the caller says with what. A comment after code, a block and a run of lines have a function each.
- 16: `Comment` and `CommentedCode` are read where the reader's answer enters, where a `dict[str, Any]` went through four functions.
- 21: the test replaces nothing and reaches the functions by the name of their module. `test_a_comment_after_code_that_is_left_out_stays_where_it_is` is new: no test tried the second way.

## done criteria

The keys of the reader's answer stand in `Comment` and `CommentedCode` alone.

## notes

E5 correction, 2026-12-20: `Change` has an explicit constructor and read-only properties rather than a new NamedTuple. Its consumers sort by `.first` and read named fields; none uses tuple behavior. `Comment` and `CommentedCode` remain Structs decoded at the external JSON boundary. The full before/after comparison remains mandatory.

`TYPESCRIPT_READER` keeps the description of its own first lines, and `scripts/strip_comments.cjs` was read and has no comment below its top. Neither `.cjs` file is in the list of `CHUNKS.md`; they belong with the scripts that run them.

In JavaScript the hook of substrate checks nothing, because it has no `node_modules`.

The functions not named here, for Python's comments, were read and break no rule.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] A script with its reader's comments, and its test; one concept.

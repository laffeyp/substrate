---
id: 1005
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1005 — the disposable install is written in steps

*Committed in substrate-ui.*

## scope

The constructor of `DisposableInstall` in `test_sync_kernel.py` has 94 lines: it writes a checkout of the app, one of substrate, an installed app with its log, sets the environment and replaces three parts of the program. Each of these becomes a method, and the constructor calls them in today's order.

## prerequisites

- 403, 602, 691, 821, 851, 854 (change the test)
- 949 (its place)
- 961, 971, 972 (change the test again)

## context_files

- `../standards/python-form.md`, rules 14 and 15
- `../sdd-kit-3/AGENTS.md`
- `tests/scripts/test_sync_kernel.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every file of the disposable install has the text it has before this card, and is written in the same order. The two commits stand at the same places in that order.
- No test changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/scripts/test_sync_kernel.py`

### Edits

1. **`tests/scripts/test_sync_kernel.py`**, the method `DisposableInstall.__init__`. Its first lines, to `self.running = True`, stay; the rest becomes this, with five methods after it. New, from below `self.running = True`:

```python
        self.log = self.home / f"Library/Logs/{APP}/substrate.log"
        self.head = self._write_ui()
        self.kernel_head = self._write_kernel()
        self.content = {Path(path).name: digest(self.kernel / path) for path in PACKAGES}
        self._write_installed_app()
        self._set_environment(patch)
        self._replace_the_outside(patch)
```

2. The five methods, after the constructor. Each holds the lines of the constructor that are named here, whole and as they stand, with their indentation:

- `def _write_ui(self):` holds the lines from the one that writes `scripts/release/sync-kernel.sh` to the one that writes `.gitignore`, the copy of the folder `sync_kernel` among them. Then, for `self.head = commit(self.ui)`, the line `head = commit(self.ui)`. Then the two lines that write `runs/notes.md` and `src/renderer/__pycache__/ignored.pyc`, and `return head`.
- `def _write_kernel(self):` holds the lines from `wheel = …` to the one that writes `token_count`, and ends with `return commit(self.kernel)`.
- `def _write_installed_app(self):` holds the lines from `refresh = {` to `self.info.write_bytes(plistlib.dumps(info))`, and then `write(self.log, self.ready_log())`.
- `def _set_environment(self, patch):` holds the dictionary `environment` and the loop that sets each of its entries.
- `def _replace_the_outside(self, patch):` holds the lines from `ticks = itertools.count()` to the last `patch.setattr(Path, "rename", tracked_rename)`, the function `tracked_rename` among them.

Where card 971 has given the constructor's arguments types, the same types stand in the two methods that take `patch`, and the others end in `-> None` or `-> str`.

3. The format:

```
uv run --project . ruff format tests/scripts/test_sync_kernel.py
```

### Content assertions

- The constructor and its methods are short: no function of the class but those that stood before this card has over 40 lines:

```
uv run --project . python - <<'PY'
import ast
from pathlib import Path

tree = ast.parse(Path("tests/scripts/test_sync_kernel.py").read_text())
(install,) = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "DisposableInstall"]
steps = {"__init__", "_write_ui", "_write_kernel", "_write_installed_app", "_set_environment", "_replace_the_outside"}
lengths = {node.name: node.end_lineno - node.lineno + 1 for node in install.body if isinstance(node, ast.FunctionDef)}
assert steps <= set(lengths), steps - set(lengths)
assert all(lengths[name] <= 40 for name in steps), lengths
PY
```

- Every text the constructor had stands in the class still:

```
bash -c 'texts() { uv run --project . python -c "import ast, sys; print(*sorted(repr(node.value) for node in ast.walk(ast.parse(sys.stdin.read())) if isinstance(node, ast.Constant)), sep=chr(10))"; }; diff <(git show HEAD:tests/scripts/test_sync_kernel.py | texts) <(texts < tests/scripts/test_sync_kernel.py)'
```

- `test "$(git diff HEAD --name-only | wc -l)" -eq 1`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_sync_kernel.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The test runs the whole update on disposable bundles.

## rules

- 14: the constructor names the parts of an install, and each part is written by one method.
- 15: what the tests read of the install is set in the constructor, in sight.

## done criteria

A reader finds each part of the disposable install by its name.

## notes

`self.log` is set earlier than today, because `_write_installed_app` writes it. `ready_log` reads only `self.app`.

The test keeps a `git` of its own. It joins the two outputs and stops after ten seconds, and `tests/support/git_commands.py` does neither.

`builder`, `runtime`, `codesign` and `boundary` stand in for the programs of an update, and are left.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One constructor, one concept.

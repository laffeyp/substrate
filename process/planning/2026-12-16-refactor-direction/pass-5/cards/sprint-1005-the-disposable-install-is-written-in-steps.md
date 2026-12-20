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

1. **`tests/scripts/test_sync_kernel.py`**, the method `DisposableInstall.__init__`. Its head, new:

```python
    def __init__(
        self, temporary: Path, patch: pytest.MonkeyPatch, capture: pytest.CaptureFixture[str]
    ) -> None:
```

Its first lines, to `self.running = True`, stay; the rest becomes this, with five methods after it. New, from below `self.running = True`:

```python
        self.log = self.home / f"Library/Logs/{APP}/substrate.log"
        self.head = self._write_ui()
        self.kernel_head = self._write_kernel()
        self.content = {Path(path).name: digest(self.kernel / path) for path in PACKAGES}
        self._write_installed_app()
        self._set_environment(patch)
        self._replace_the_outside(patch)
```

2. The five methods, after the constructor. Their lines are the constructor's, as cards 403 to 854 leave them. New:

```python
    def _write_ui(self) -> str:
        write(self.ui / "scripts/release/sync-kernel.sh", SCRIPT.read_text())
        shutil.copytree(
            SCRIPT.parent / "sync_kernel",
            self.ui / "scripts/release/sync_kernel",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        write(self.ui / "src/main/identity.json", json.dumps({"next": IDENTITY}))
        pin = '[tool.uv.sources]\nsubstrate-kernel = {path = "../substrate"}'
        write(self.ui / "pyproject.toml", pin)
        write(self.ui / "package.json", '{"version": "14.0.0"}')
        write(self.ui / "package-lock.json", "{}")
        write(self.ui / "server.py", "# shipping entry\n")
        write(self.ui / "build/entitlements.mac.plist", "signed entitlements")
        write(self.ui / "src/renderer/.gitignore", "/ignored.ts\n")
        write(self.ui / ".gitignore", "/.venv/\n/build/python/\n__pycache__/\n")
        head = commit(self.ui)
        write(self.ui / "runs/notes.md", "nonshipping evidence")
        write(self.ui / "src/renderer/__pycache__/ignored.pyc", "generated cache")
        return head

    def _write_kernel(self) -> str:
        wheel = f"[tool.hatch.build.targets.wheel]\npackages = {json.dumps(PACKAGES)}\n"
        write(self.kernel / "pyproject.toml", f'[project]\nversion = "2.0.0"\n{wheel}')
        for path in PACKAGES:
            write(self.kernel / path / "__init__.py", "# current kernel")
        token_count = self.kernel / "src/substrate_language_models/token_count.py"
        write(token_count, "def count_tokens(_):\n    return 2\n")
        return commit(self.kernel)

    def _write_installed_app(self) -> None:
        refresh = {
            "distribution": "substrate-kernel",
            "version": "2.0.0",
            "selected_source": str(self.kernel),
            "editable": False,
            "packages_sha256": self.content,
        }
        write(self.ui / ".venv/substrate-kernel-refresh.json", json.dumps(refresh))
        write(self.store, "untouched state")
        write(self.app / "Contents/Resources/old-only", "original bytes")
        info = {
            "CFBundleIdentifier": IDENTITY["appId"],
            "CFBundleName": APP,
            "CFBundleExecutable": "Substrate",
            "CFBundleShortVersionString": "14.0.0",
            "CFBundleVersion": "20",
            "CFBundleURLTypes": [{"CFBundleURLSchemes": [IDENTITY["scheme"]]}],
            "SubstrateUICommit": self.head,
            "SubstrateKernelCommit": "prior",
        }
        self.info.write_bytes(plistlib.dumps(info))
        write(self.log, self.ready_log())

    def _set_environment(self, patch: pytest.MonkeyPatch) -> None:
        environment = {
            "HOME": str(self.home),
            "SUBSTRATE_APP": APP,
            "SUBSTRATE_APPLICATIONS_DIR": str(self.app.parent),
            "SUBSTRATE_INSTALL": "caller choice",
            "SUBSTRATE_UI_COMMIT": "caller commit",
            "SUBSTRATE_HOME": str(self.store.parents[1]),
            "SUBSTRATE_DAEMON_SOCK": "existing user daemon",
            "SMOKE_UNSIGNED": "1",
            "SMOKE_TARGET": "source",
            "SHELL": "/bin/bash",
            "PATH": os.environ["PATH"] + ":/fixture path with ' and $(printf changed)",
        }
        for key, value in environment.items():
            patch.setenv(key, value)

    def _replace_the_outside(self, patch: pytest.MonkeyPatch) -> None:
        ticks = itertools.count()
        clock = SimpleNamespace(monotonic=lambda: next(ticks), sleep=lambda _: None)
        patch.setattr(installed_app, "time", clock)
        patch.setattr(installed_app, "is_healthy", lambda port: port == "43123")
        self.run = self.output_of = self.boundary

        rename = Path.rename

        def tracked_rename(path: Path, target: Path) -> Path:
            incoming = ".incoming-" in path.name
            self.events.append("rename:incoming" if incoming else "rename:original")
            if self.problem == "promote" and incoming:
                raise OSError("fixture promotion failed")
            return rename(path, target)

        patch.setattr(Path, "rename", tracked_rename)
```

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
bash -c 'texts() { uv run --project . python -c "import ast, sys; print(*sorted(repr(node.value) for node in ast.walk(ast.parse(sys.stdin.read())) if isinstance(node, ast.Constant) and isinstance(node.value, str)), sep=chr(10))"; }; diff <(git show HEAD:tests/scripts/test_sync_kernel.py | texts) <(texts < tests/scripts/test_sync_kernel.py)'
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

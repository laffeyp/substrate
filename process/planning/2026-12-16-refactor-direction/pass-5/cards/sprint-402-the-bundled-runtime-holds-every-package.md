---
id: 402
status: pending
phase: 5
pass_kind: functional
---

# Sprint 402 — the bundled runtime holds and checks every package

*Committed in substrate-ui.*

## scope

`scripts/fetch-python-runtime.sh` keeps every import package of substrate's wheel loose on disk and imports every module of each in its gate, where it named `substrate` and `examples`. The gate passes over `substrate_testing` but for its `conformance`. The check for uncommitted changes reads `example_topologies/`, and the token check imports `substrate_language_models`.

## prerequisites

- 1145 (completes the installation checks for the substrate that has the packages)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What the app bundles"
- `scripts/fetch-python-runtime.sh`
- `tests/test_runtime_packaging.py`
- `tests/test_shell_scripts_name_real_modules.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- A package with a compiled extension is still found and kept loose.
- The gate still refuses a bundled pytest, a package found outside the bundle, and a module that cannot import.
- The gate still executes no test helper and no `__main__`.

## artifact contract

### Files created

- none

### Files modified

- `scripts/fetch-python-runtime.sh`
- `tests/test_runtime_packaging.py`

### Edits

Line numbers are those of `c8944615`.

**`scripts/fetch-python-runtime.sh`**, line 64. Old:

```bash
#   clean ../substrate (src/, examples/ and pyproject.toml): the wheel is built from `git archive HEAD`,
```

New:

```bash
#   clean ../substrate (src/, example_topologies/, pyproject.toml): the wheel is built from `git archive HEAD`,
```

Line 71. Old:

```bash
KERNEL_DIRTY="$(git -C "$SUBSTRATE_REPO" status --porcelain -- src/ examples/ pyproject.toml)"
```

New:

```bash
KERNEL_DIRTY="$(git -C "$SUBSTRATE_REPO" status --porcelain -- src/ example_topologies/ pyproject.toml)"
KERNEL_PACKAGE_NAMES="$("$UI_PY" -I -c 'import pathlib, sys, tomllib; project = tomllib.loads(pathlib.Path(sys.argv[1]).read_text()); print(*(pathlib.Path(path).name for path in project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]))' "$SUBSTRATE_REPO/pyproject.toml")"
read -r -a KERNEL_PACKAGES <<< "$KERNEL_PACKAGE_NAMES"
```

Lines 163–172. Old:

```bash
#      - substrate: ships role prompts and other package-data .md
#        files that the runtime reads via
#        `Path(substrate.__file__).parent / "topologies/session/prompt_assembly/..."`.
#        `pathlib.Path` cannot descend into a zip archive, so the
#        lookup fails with `no role prompt found for --role 'default'`
#        the moment the packaged .app tries to open a live session.
#        Found 2026-09-28 via packaged_app_smoke: POST /api/session
#        returned 400 with the "Looked in: .../_bundle.zip/substrate/
#        topologies/session/prompt_assembly/" message. Keep substrate loose
#        until it grows an importlib.resources-based prompt loader.
```

New:

```bash
#      - every package of the kernel's wheel: they ship data, such as the
#        tokenizer, that a module reads by a path beside itself, and
#        `pathlib.Path` cannot descend into a zip archive.
```

Line 174. Old:

```bash
LOOSE=(substrate examples)
```

New:

```bash
LOOSE=("${KERNEL_PACKAGES[@]}")
```

Line 177. Old:

```bash
  case "$name" in substrate|examples|*.dist-info|*.pth|__pycache__) continue ;; esac
```

New:

```bash
  case "$name" in *.dist-info|*.pth|__pycache__) continue ;; esac
  case " ${KERNEL_PACKAGES[*]} " in *" $name "*) continue ;; esac
```

Line 211, its import inside a longer quoted shell command. Replace this inline substring once; the newline before the closing fence is not part of either substring. Keep the rest of the shell command unchanged. Old:

```
from substrate.models.token_count import count_tokens;
```

New:

```
from substrate_language_models.token_count import count_tokens;
```

Lines 213–217. Old:

```bash
# 8. Reachable-import gate. Every module of the bundled kernel package must import against the
#    bundled site-packages: a module that cannot would fail the packaged app's first turn. The
#    test helpers (`testing_support`) import pytest, which the app does not ship.
#    Classify entries before importing package initializers so excluded trees never execute.
"$PY" -I -B - "$SP" <<'IMPORT_GATE'
```

New:

```bash
# 8. Reachable-import gate. Every module of the bundled kernel packages must import against the
#    bundled site-packages: a module that cannot would fail the packaged app's first turn. The
#    test helpers (`substrate_testing` but for its `conformance`, and their old path
#    `testing_support`) import pytest, which the app does not ship.
#    Classify entries before importing package initializers so excluded trees never execute.
"$PY" -I -B - "$SP" "${KERNEL_PACKAGES[@]}" <<'IMPORT_GATE'
```

Lines 224–242. Old:

```python
expected = Path(sys.argv[1]).resolve() / 'substrate'
spec = find_spec('substrate')
if spec is None or spec.origin is None or Path(spec.origin).resolve().parent != expected:
    origin = spec.origin if spec is not None else None
    sys.exit(f'[fetch-python-runtime] expected bundled substrate under {expected}, found {origin}')
if find_spec('pytest') is not None:
    sys.exit('[fetch-python-runtime] pytest is present in the bundled runtime')

import examples
import substrate

failed = []


def check_package(package):
    checked = 0
    for member in pkgutil.iter_modules(package.__path__, package.__name__ + '.'):
        if member.name.rsplit('.', 1)[-1] in {'testing_support', '__main__'}:
            continue
```

New:

```python
site, packages = Path(sys.argv[1]).resolve(), sys.argv[2:]
for package in packages:
    expected = site / package
    spec = find_spec(package)
    if spec is None or spec.origin is None or Path(spec.origin).resolve().parent != expected:
        origin = spec.origin if spec is not None else None
        sys.exit(f'[fetch-python-runtime] expected bundled {package} under {expected}, found {origin}')
if find_spec('pytest') is not None:
    sys.exit('[fetch-python-runtime] pytest is present in the bundled runtime')

failed = []


def is_test_helper(module):
    parts = module.split('.')
    return parts[-1] == 'testing_support' or (
        parts[0] == 'substrate_testing' and parts[1] != 'conformance'
    )


def check_package(package):
    checked = 0
    for member in pkgutil.iter_modules(package.__path__, package.__name__ + '.'):
        if is_test_helper(member.name) or member.name.endswith('.__main__'):
            continue
```

Line 254. Old:

```python
checked = check_package(substrate) + check_package(examples)
```

New:

```python
checked = sum(check_package(importlib.import_module(package)) for package in packages)
```

**`tests/test_runtime_packaging.py`**, the runtime fixture. Old:

```python
    venv.create(prefix, with_pip=False)
```

New:

```python
    venv.create(prefix, with_pip=False, symlinks=True)
```

Lines 100–113. Old:

```python
def _run_gate(runtime: tuple[Path, Path]) -> subprocess.CompletedProcess[str]:
```

New:

```python
def _run_gate(runtime: tuple[Path, Path], *packages: str) -> subprocess.CompletedProcess[str]:
```

Old:

```python
    python, site_packages = runtime
    return subprocess.run(
        ["bash", "-eu", "-c", 'PY="$1"\nSP="$2"\n' + gate[0], "import-gate", python, site_packages],
```

New:

```python
    python, site_packages = runtime
    settings = 'PY="$1"\nSP="$2"\nshift 2\nKERNEL_PACKAGES=("$@")\n'
    return subprocess.run(
        ["bash", "-eu", "-c", settings + gate[0], "import-gate", python, site_packages, *packages],
```

Lines 130–147. Old:

```python
    _write_module(site_packages, "substrate/__init__.py")
    _write_module(site_packages, "examples/__init__.py")
    _write_module(site_packages, "substrate/production/__init__.py")
    _write_module(
        site_packages, "substrate/production/worker.py", "assert __name__.endswith('.worker')\n"
    )
    for name in (
        "testing_support/__init__.py",
        "production/testing_support.py",
        "production/__main__.py",
    ):
        _write_module(
            site_packages, f"substrate/{name}", "raise SystemExit('executed an excluded module')\n"
        )

    result = _run_gate(runtime)
    assert result.returncode == 0, result.stderr
    assert "import gate ok (2 modules)" in result.stdout
```

New:

```python
    for name in (
        "example_topologies/__init__.py",
        "example_topologies/debate.py",
        "substrate/__init__.py",
        "substrate/production/__init__.py",
        "substrate_testing/__init__.py",
        "substrate_testing/conformance/__init__.py",
        "substrate_testing/conformance/report.py",
    ):
        _write_module(site_packages, name)
    _write_module(
        site_packages, "substrate/production/worker.py", "assert __name__.endswith('.worker')\n"
    )
    for name in (
        "substrate/testing_support/__init__.py",
        "substrate/production/testing_support.py",
        "substrate/production/__main__.py",
        "substrate_testing/runtime_faults.py",
    ):
        _write_module(site_packages, name, "raise SystemExit('executed an excluded module')\n")

    result = _run_gate(runtime, "substrate", "substrate_testing", "example_topologies")
    assert result.returncode == 0, result.stderr
    assert "import gate ok (5 modules)" in result.stdout
```

Lines 150–161. Old:

```python
def test_gate_detects_a_production_dependency_on_pytest(runtime: tuple[Path, Path]) -> None:
    _, site_packages = runtime
    _write_module(site_packages, "substrate/__init__.py")
    _write_module(site_packages, "examples/__init__.py")
    _write_module(site_packages, "substrate/testing/__init__.py")
    _write_module(site_packages, "substrate/testing/module.py", "import pytest\n")

    result = _run_gate(runtime)
    assert result.returncode == 1
    assert (
        "substrate.testing.module -> ModuleNotFoundError: No module named 'pytest'" in result.stderr
    )
```

New:

```python
@pytest.mark.parametrize("folder", ["substrate/testing", "substrate_testing/conformance"])
def test_gate_detects_a_production_dependency_on_pytest(
    runtime: tuple[Path, Path], folder: str
) -> None:
    _, site_packages = runtime
    package = folder.partition("/")[0]
    _write_module(site_packages, f"{package}/__init__.py")
    _write_module(site_packages, f"{folder}/__init__.py")
    _write_module(site_packages, f"{folder}/module.py", "import pytest\n")

    result = _run_gate(runtime, package)

    module = f"{folder.replace('/', '.')}.module"
    assert result.returncode == 1
    assert f"{module} -> ModuleNotFoundError: No module named 'pytest'" in result.stderr


def test_gate_names_a_package_of_the_wheel_that_is_not_bundled(runtime: tuple[Path, Path]) -> None:
    _, site_packages = runtime
    _write_module(site_packages, "substrate/__init__.py")

    result = _run_gate(runtime, "substrate", "example_topologies")

    assert result.returncode == 1
    assert "expected bundled example_topologies under" in result.stderr
```

Lines 169 and 182, in the last two tests, each. Old:

```python
    result = _run_gate(runtime)
```

New, in both:

```python
    result = _run_gate(runtime, "substrate")
```

Before checks, format the changed Python test:

```sh
uv run --project . ruff format tests/test_runtime_packaging.py
```

### Content assertions

- `sh -c '! grep -nE "substrate\.models|substrate examples|import examples|src/ examples/" scripts/fetch-python-runtime.sh'`
- `sh -c 'test "$(grep -c "KERNEL_PACKAGES\[" scripts/fetch-python-runtime.sh)" -eq 3'`
- The line that reads the packages names those of the wheel, in the bash of macOS:

```
/bin/bash -euo pipefail -c '
UI_PY=.venv/bin/python
SUBSTRATE_REPO=../substrate
eval "$(grep "^KERNEL_PACKAGE_NAMES=" scripts/fetch-python-runtime.sh)"
read -r -a KERNEL_PACKAGES <<< "$KERNEL_PACKAGE_NAMES"
for package in substrate substrate_testing substrate_tools example_topologies; do
  case " ${KERNEL_PACKAGES[*]} " in *" $package "*) ;; *) exit 1 ;; esac
done
'
```

### Command exit codes

- `bash -n scripts/fetch-python-runtime.sh` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/fetch-python-runtime.sh` returns 0
- `uv run --project . ruff check tests/test_runtime_packaging.py` returns 0
- `uv run --project . ruff format --check tests/test_runtime_packaging.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_runtime_packaging.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_runtime_packaging.py tests/test_shell_scripts_name_real_modules.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The tests run the gate as the script holds it, against a small environment: three packages that pass, a helper that must not run, a module of each kind that needs pytest, and a package that is not there. The whole script downloads an interpreter and builds the runtime; it runs at the close of the pass (`RUNBOOK.md`, "The built app").

## rules

- 12: the packages are read from the list the wheel is built from.
- 14: `is_test_helper` answers one question.
- 21: each test names one behavior of the gate.

## done criteria

A package that joins the wheel is bundled loose, precompiled and imported by the gate with no change here.

## notes

E5 correction, 2026-12-20: the first stop treated the inline import's fence newline as part of its match. It is explicitly a substring of the longer shell command. The runtime fixture also retains its interpreter by symlink, as 1143 does for the install fixture, so the managed macOS interpreter finds its relative shared library. All gate assertions remain unchanged; no full runtime build is added to this card.

`testing_support` stays among what the gate passes over while `src/substrate/testing_support/` stands: its modules read `substrate_testing`. `closing` takes the name out of the gate, of its comment and of the test with the folder.

The old bullet on `substrate` told of role prompts that have been in the app's own `topologies/session/` since sprint 201.

`mapfile` is not in the bash of macOS, 3.2, so the names go through `read -a`. The writer ran that line and the `case` against the real `pyproject.toml` there. The gate itself has not been run.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

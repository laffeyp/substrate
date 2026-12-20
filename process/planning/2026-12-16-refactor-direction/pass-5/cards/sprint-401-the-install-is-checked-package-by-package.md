---
id: 401
status: superseded
phase: 5
pass_kind: functional
---

# Sprint 401 — the install is checked package by package

Superseded under E5 by 1143, 1144 and 1145, in that order before 402. Do not build 401. `../DECK-recut-401.md` records the recut and review.

*Committed in substrate-ui.*

## scope

`scripts/install-local-substrate.sh` compares every import package of substrate's wheel with the one it installed, where it compared `substrate` and `examples`. It reads the packages from the wheel's own list in substrate's `pyproject.toml`. The stamp it writes holds the digest of each.

## prerequisites

- 186 (substrate holds its new packages, and the app's commit hook passes again)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `scripts/install-local-substrate.sh`
- `tests/test_installed_substrate_boundary.py`
- `../substrate/pyproject.toml`, `[tool.hatch.build.targets.wheel]`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- Every field the stamp has today stays, with its meaning: `source_content_sha256` and `installed_content_sha256` are still the digests of `substrate`.
- A package that is missing, outside the virtual environment or stale stops the script, as `substrate` and `examples` do today.
- The two files of the stamp stay the same, byte for byte.

## artifact contract

### Files created

- none

### Files modified

- `scripts/install-local-substrate.sh`
- `tests/test_installed_substrate_boundary.py`

### Edits

Line numbers are those of `c8944615`. The first step installs the substrate that stands beside the app:

```
bash scripts/install-local-substrate.sh
```

**`scripts/install-local-substrate.sh`**, lines 57–59. Old:

```python
source_package = source_root / "src" / "substrate"
if not source_package.is_dir():
    raise SystemExit(f"selected source package is missing: {source_package}")
```

New:

```python
with (source_root / "pyproject.toml").open("rb") as source_project_file:
    source_project = tomllib.load(source_project_file)
package_paths = source_project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]
source_packages = {Path(path).name: source_root / path for path in package_paths}
for source_package in source_packages.values():
    if not source_package.is_dir():
        raise SystemExit(f"selected source package is missing: {source_package}")
```

Lines 82–87. Old:

```python
source_files = package_files(source_package)
with (source_root / "pyproject.toml").open("rb") as source_project_file:
    source_project = tomllib.load(source_project_file)
source_inputs = {f"src/substrate/{name}": data for name, data in source_files.items()}
example_files = package_files(source_root / "examples")
source_inputs.update({f"examples/{name}": data for name, data in example_files.items()})
```

New:

```python
source_files = {name: package_files(folder) for name, folder in source_packages.items()}
source_inputs = {
    f"{path}/{name}": data
    for path in package_paths
    for name, data in source_files[Path(path).name].items()
}
```

Lines 147–168. Old:

```python
spec = importlib.util.find_spec("substrate")
if spec is None or spec.origin is None:
    raise SystemExit("cannot locate installed substrate package")
installed_package = Path(spec.origin).resolve().parent
require_under(installed_package, site_packages, "substrate package import")
installed_files = package_files(installed_package)
source_digest = content_digest(source_files)
installed_digest = content_digest(installed_files)
if source_files != installed_files:
    missing = sorted(source_files.keys() - installed_files.keys())
    extra = sorted(installed_files.keys() - source_files.keys())
    changed = sorted(
        path for path in source_files.keys() & installed_files.keys()
        if source_files[path] != installed_files[path]
    )
    raise SystemExit(
        "installed substrate-kernel content is stale; "
        f"missing={missing[:10]}, extra={extra[:10]}, changed={changed[:10]}"
    )
installed_examples = package_files(installed_package.parent / "examples")
if example_files != installed_examples:
    raise SystemExit("installed examples are stale")
```

New:

```python

def installed_folder(package: str) -> Path:
    spec = importlib.util.find_spec(package)
    if spec is None or spec.origin is None:
        raise SystemExit(f"cannot locate installed package {package}")
    folder = Path(spec.origin).resolve().parent
    require_under(folder, site_packages, f"{package} package import")
    return folder


def require_current(package: str, source: dict[str, bytes], installed: dict[str, bytes]) -> None:
    if source == installed:
        return
    missing = sorted(source.keys() - installed.keys())
    extra = sorted(installed.keys() - source.keys())
    changed = sorted(
        path for path in source.keys() & installed.keys() if source[path] != installed[path]
    )
    raise SystemExit(
        f"installed substrate-kernel content is stale in {package}; "
        f"missing={missing[:10]}, extra={extra[:10]}, changed={changed[:10]}"
    )


installed_packages = {name: installed_folder(name) for name in source_packages}
installed_files = {name: package_files(folder) for name, folder in installed_packages.items()}
for name in source_packages:
    require_current(name, source_files[name], installed_files[name])
source_digests = {name: content_digest(files) for name, files in source_files.items()}
installed_digests = {name: content_digest(files) for name, files in installed_files.items()}
```

Lines 177–180. Old:

```python
distribution_contents = {f"substrate/{name}": data for name, data in installed_files.items()}
distribution_contents.update(
    {f"examples/{name}": data for name, data in installed_examples.items()}
)
```

New:

```python
distribution_contents = {
    f"{package}/{name}": data
    for package, files in installed_files.items()
    for name, data in files.items()
}
```

Lines 193–194, in `provenance`. Old:

```python
    "source_package": str(source_package),
    "source_content_sha256": source_digest,
```

New:

```python
    "source_package": str(source_packages["substrate"]),
    "source_content_sha256": source_digests["substrate"],
    "packages_sha256": installed_digests,
```

Line 198. Old:

```python
    "installed_package": str(installed_package),
```

New:

```python
    "installed_package": str(installed_packages["substrate"]),
```

Line 201. Old:

```python
    "installed_content_sha256": installed_digest,
```

New:

```python
    "installed_content_sha256": installed_digests["substrate"],
```

Line 213. Old:

```python
print(f"verified substrate-kernel {distribution.version}: {source_digest}")
```

New:

```python
print(f"verified substrate-kernel {distribution.version}: {', '.join(source_packages)}")
```

**`tests/test_installed_substrate_boundary.py`**, line 38. Old:

```python
def _verify_install(site: Path, checkout: Path) -> Path:
```

New:

```python
def _wheel_packages(checkout: Path) -> list[str]:
    project = tomllib.loads((checkout / "pyproject.toml").read_text())
    return project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]


def _verify_install(site: Path, checkout: Path) -> Path:
```

Lines 58–62. Old:

```python
    current = _package_contents(checkout / "src" / "substrate")
    assert current and _package_contents(origin.parent) == current, (
        "The installed substrate-kernel differs from the UI pin. "
        "Refresh it with scripts/install-local-substrate.sh."
    )
```

New:

```python
    for path in _wheel_packages(checkout):
        current = _package_contents(checkout / path)
        assert current and _package_contents(site / Path(path).name) == current, (
            f"The installed {Path(path).name} differs from the UI pin. "
            "Refresh it with scripts/install-local-substrate.sh."
        )
```

Lines 147–149. Old:

```python
    for name, module in sys.modules.copy().items():
        if name == "substrate" or name.startswith("substrate."):
            assert Path(module.__file__).resolve().is_relative_to(origin.parent), name
```

New:

```python
    packages = {Path(path).name for path in _wheel_packages(checkout)}
    for name, module in sys.modules.copy().items():
        package = name.partition(".")[0]
        if package in packages:
            assert Path(module.__file__).resolve().is_relative_to(site / package), name
```

Lines 167–169. Old:

```python
    source = checkout / "src/substrate"
    source.mkdir(parents=True)
    (source / "__init__.py").write_text("value = 'old'\n")
```

New:

```python
    source = checkout / "src/substrate"
    examples = checkout / "example_topologies"
    for package in (source, examples):
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("value = 'old'\n")
```

Line 173. Old:

```python
        '[tool.hatch.build.targets.wheel]\npackages = ["src/substrate"]\n'
```

New:

```python
        '[tool.hatch.build.targets.wheel]\npackages = ["src/substrate", "example_topologies"]\n'
```

The fixture interpreter creation. Old:

```python
    venv.create(venv_root, with_pip=False)
```

New:

```python
    venv.create(venv_root, with_pip=False, symlinks=True)
```

Line 194. Old:

```python
    shutil.copytree(source, site / "substrate")
```

New:

```python
    shutil.copytree(source, site / "substrate")
    shutil.copytree(examples, site / "example_topologies")
```

Lines 240–245. Old:

```python
    inputs = {
        name: (checkout / name).read_bytes()
        for name in ("pyproject.toml", "README.md", "LICENSE", "src/substrate/__init__.py")
    }
    metadata = _package_contents(info)
    package = _package_contents(source)
```

New:

```python
    inputs = {
        name: (checkout / name).read_bytes()
        for name in (
            "pyproject.toml",
            "README.md",
            "LICENSE",
            "src/substrate/__init__.py",
            "example_topologies/__init__.py",
        )
    }
    metadata = _package_contents(info)
    core = _package_contents(source)
    topologies = _package_contents(examples)
```

Lines 249–250. Old:

```python
    assert recorded["source_content_sha256"] == expected_digest(package)
    assert recorded["installed_content_sha256"] == expected_digest(package)
```

New:

```python
    assert recorded["source_content_sha256"] == expected_digest(core)
    assert recorded["installed_content_sha256"] == expected_digest(core)
    assert recorded["packages_sha256"] == {
        "substrate": expected_digest(core),
        "example_topologies": expected_digest(topologies),
    }
```

Line 255. Old:

```python
            **{f"substrate/{name}": data for name, data in package.items()},
```

New:

```python
            **{f"substrate/{name}": data for name, data in core.items()},
            **{f"example_topologies/{name}": data for name, data in topologies.items()},
```

Lines 321–329. Old:

```python
    (source / "__init__.py").write_text("value = 'new'\n")
    stale = subprocess.run(
        ["bash", script], env=environment, capture_output=True, text=True, timeout=10
    )
    assert stale.returncode == 1, stale.stdout + stale.stderr
    assert "installed substrate-kernel content is stale" in stale.stderr
    assert "changed=['__init__.py']" in stale.stderr
    assert stamp.read_bytes() == fresh_stamp
    assert compatibility_stamp.read_bytes() == fresh_stamp
```

New:

```python
    for package in (source, examples):
        (package / "__init__.py").write_text("value = 'new'\n")
        stale = subprocess.run(
            ["bash", script], env=environment, capture_output=True, text=True, timeout=10
        )
        (package / "__init__.py").write_text("value = 'old'\n")
        assert stale.returncode == 1, stale.stdout + stale.stderr
        assert f"substrate-kernel content is stale in {package.name}" in stale.stderr
        assert "changed=['__init__.py']" in stale.stderr
        assert stamp.read_bytes() == fresh_stamp
        assert compatibility_stamp.read_bytes() == fresh_stamp
```

### Content assertions

- `sh -c '! grep -n "examples" scripts/install-local-substrate.sh'`
- The script runs again as it now stands, and its stamp names every package of the wheel:

```
bash scripts/install-local-substrate.sh
uv run --project . python -c '
import json, tomllib
from pathlib import Path
wheel = tomllib.loads(Path("../substrate/pyproject.toml").read_text())["tool"]["hatch"]["build"]["targets"]["wheel"]
stamp = json.loads(Path(".venv/substrate-install.json").read_text())
assert list(stamp["packages_sha256"]) == sorted(Path(path).name for path in wheel["packages"])
assert stamp["packages_sha256"]["substrate"] == stamp["source_content_sha256"]
'
```

### Command exit codes

- `uv run --project . ruff check tests/test_installed_substrate_boundary.py` returns 0
- `uv run --project . ruff format --check tests/test_installed_substrate_boundary.py` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/install-local-substrate.sh` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_installed_substrate_boundary.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The content assertion runs the script on the real wheel. The test runs it on a small one of two packages, makes each package stale in turn, and reads which one the script names.

## rules

- 12: the packages are read from the list the wheel is built from; no second list is kept here.
- 14: finding a package and judging it are two functions.
- 16: one fact, one home: a package that joins or leaves the wheel changes no line of this script.

## done criteria

No package of the wheel can be stale in the app's environment without the script naming it.

## notes

E5 correction, 2026-12-20: the fixture copied the managed Python executable without its relative shared library, aborting before the verifier ran. The installed stdlib `venv.create` supports `symlinks=True`; a separate temporary-environment probe reproduced exit -6 with the default copy and exit 0 with that option on the worktree's Python 3.14.4. The fixture now links its interpreter while retaining its own environment and all verifier assertions. Card 1003 carries the same option when it later extracts the fixture.

The form of the app says that the scripts "name every package of the wheel". They name them by reading the list, so `closing` takes `examples` out of `pyproject.toml` and this script follows.

`packages_sha256` is written with `sort_keys`, so the assertion compares with the sorted names. Card 403 reads it.

The test file keeps its name: `app-tests-daemon` lists it. Card 418 takes `substrate_boundary` out of it.

The writer has not run this script or this test. A run on copies was refused, and the brief allows no card on a copy of the tree.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

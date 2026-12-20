---
id: 1145
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1145 — the boundary test checks every wheel package

*Committed in substrate-ui. Last replacement for superseded 401.*

## scope

The boundary test compares every wheel package and the origins of its loaded modules. The refresh fixture includes two packages and verifies their digests and independent stale-content rejection.

## prerequisites

- 1143 (fixture interpreter symlink)
- 1144 (installer checks the wheel list and writes package digests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, Comments and Build and verification commands
- `tests/test_installed_substrate_boundary.py`
- `scripts/install-local-substrate.sh`
- `../substrate/pyproject.toml`, wheel packages

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- All record, provenance, metadata, revision and stamp assertions stay.
- The interpreter still runs with `-I -S -B`; timeouts stay 10 and 30 seconds.
- The symlink option from 1143 stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_installed_substrate_boundary.py`

### Edits

Line numbers refer to `acc90ce1`; 1143 changes only the `venv.create` line. Line 38, old:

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

Lines 58–62, old:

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

Lines 147–149, old:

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

Lines 167–169, old:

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

Line 173, old:

```python
        '[tool.hatch.build.targets.wheel]\npackages = ["src/substrate"]\n'
```

New:

```python
        '[tool.hatch.build.targets.wheel]\npackages = ["src/substrate", "example_topologies"]\n'
```

Line 194, old:

```python
    shutil.copytree(source, site / "substrate")
```

New:

```python
    shutil.copytree(source, site / "substrate")
    shutil.copytree(examples, site / "example_topologies")
```

Lines 240–245, old:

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

Lines 249–250, old:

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

Line 255, old:

```python
            **{f"substrate/{name}": data for name, data in package.items()},
```

New:

```python
            **{f"substrate/{name}": data for name, data in core.items()},
            **{f"example_topologies/{name}": data for name, data in topologies.items()},
```

Lines 321–329, old:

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

Before checks:

```sh
uv run --project . ruff format tests/test_installed_substrate_boundary.py
```

### Content assertions

Each returns 0:

```sh
grep -Fq 'venv.create(venv_root, with_pip=False, symlinks=True)' tests/test_installed_substrate_boundary.py
grep -Fq 'for path in _wheel_packages(checkout):' tests/test_installed_substrate_boundary.py
grep -Fq 'assert recorded["packages_sha256"] == {' tests/test_installed_substrate_boundary.py
```

### Command exit codes

Every command returns 0:

```sh
uv run --project . ruff check tests/test_installed_substrate_boundary.py
uv run --project . ruff format --check tests/test_installed_substrate_boundary.py
uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_installed_substrate_boundary.py
uv run --project . python scripts/check_names.py
uv run --project . mypy server.py daemon topologies launch command_line
uv run --project . lint-imports
uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider
git add tests/test_installed_substrate_boundary.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1145: the boundary test checks every wheel package"
```

The normal hook is mandatory; stop under E4 on failure.

## observation contract

The isolated interpreter runs the public topology and headless session and checks loaded-module origins for all wheel packages. The disposable checkout independently makes each of its two packages stale, expects the named refusal and confirms both stamps stay unchanged.

## done criteria

The boundary and fixture cover every declared package, with all existing provenance and behavior checks passing.

## notes

Together 1143–1145 produce exactly corrected 401's source, with formatting before checks. Rules 12 and 16 reuse `_package_contents`, `expected_digest`, the existing fixture and the wheel list. Rule 21 keeps the script's public interface as the tested boundary. No test, assertion, timeout or default is removed, and no dataclass or constructor is added. Card 1003 later splits the existing fixture; this card does not anticipate that separate work.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context covers the test and installer.
- [x] Emits introduces no tag.
- [x] Assertions and commands require exit 0.
- [x] Observation checks the actual verifier and records.
- [x] One file, one package-boundary check.

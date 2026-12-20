---
id: 1144
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1144 — the installer checks every wheel package

*Committed in substrate-ui. Second replacement for superseded 401.*

## scope

The installer reads the wheel package list from substrate's `pyproject.toml`, compares each installed package with its source, and stamps each digest. The existing boundary tests stay unchanged.

## prerequisites

- 1143, which links the fixture interpreter and installs the sibling substrate.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, Comments and Build and verification commands
- `scripts/install-local-substrate.sh`
- `tests/test_installed_substrate_boundary.py`
- `../substrate/pyproject.toml`, `[tool.hatch.build.targets.wheel]`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- All provenance fields retain their meanings; the two core content digests still describe `substrate`.
- Every wheel package is checked for missing, outside-environment and stale content.
- Both stamp files contain identical bytes; verification fails before either stamp is changed.
- Pin, metadata, revision, distribution-file and editable-install checks stay.

## artifact contract

### Files created

- none

### Files modified

- `scripts/install-local-substrate.sh`

### Edits

Line numbers refer to `acc90ce1`; 1143 leaves this script unchanged. Lines 57–59, old:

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

Lines 82–87, old:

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

Lines 147–168, old:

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

New (including the leading blank line):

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

Lines 177–180, old:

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

Lines 193–194, old:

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

Line 198, old:

```python
    "installed_package": str(installed_package),
```

New:

```python
    "installed_package": str(installed_packages["substrate"]),
```

Line 201, old:

```python
    "installed_content_sha256": installed_digest,
```

New:

```python
    "installed_content_sha256": installed_digests["substrate"],
```

Line 213, old:

```python
print(f"verified substrate-kernel {distribution.version}: {source_digest}")
```

New:

```python
print(f"verified substrate-kernel {distribution.version}: {', '.join(source_packages)}")
```

The script has no configured formatter for its shell or embedded Python. Preserve these blocks exactly; the normal hook formats eligible staged files before checks.

### Content assertions

Each returns 0. Run the real-wheel installation before the tests:

```sh
sh -c '! grep -n "examples" scripts/install-local-substrate.sh'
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

Every command returns 0:

```sh
uvx pre-commit@4.7.0 run shellcheck --files scripts/install-local-substrate.sh
uv run --project . python scripts/check_names.py
uv run --project . mypy server.py daemon topologies launch command_line
uv run --project . lint-imports
uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider
git add scripts/install-local-substrate.sh
git -c core.hooksPath=.githooks commit -m "pass 5, card 1144: the installer checks every wheel package"
```

The normal hook is mandatory; stop under E4 on failure.

## observation contract

The content assertion installs and checks every real wheel package. The unchanged fixture checks the one package its wheel declares, provenance, metadata, both stamps and rejection of stale content. Extra stamp fields do not invalidate its named-field assertions.

## done criteria

Every wheel package has matching installed content and a stamped digest; the existing tests and normal hook pass.

## notes

These are exactly the installer edits of corrected 401. Rules 12 and 16: the existing wheel list supplies the names, and existing `package_files`, `content_digest` and `require_under` retain their jobs. Rule 14: locating a package and comparing its content remain separate functions. No class or hidden constructor is added. Card 1145 extends the fixture and boundary check; no later card changes the result required here.

## self-review checklist

- [x] Scope names one verifiable property.
- [x] Context includes source and immediate interfaces.
- [x] Emits introduces no tag.
- [x] Assertions and commands require exit 0.
- [x] Real-wheel and fixture observations are present.
- [x] One file, one installation check.

---
id: 403
status: pending
phase: 5
pass_kind: functional
---

# Sprint 403 — an update of the app compares every package

*Committed in substrate-ui.*

## scope

`scripts/sync-kernel.sh` compares every import package of substrate's wheel, in the runtime it built and in the signed bundle, where it compared `substrate` and, in the runtime alone, `examples`. Its audit of the bundled interpreter imports `substrate_language_models`.

## prerequisites

- 1145 (the completed install chain stamps `packages_sha256`)
- 402 (the runtime holds every package loose)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `scripts/sync-kernel.sh`
- `tests/test_sync_kernel.py`
- `scripts/install-local-substrate.sh`, as card 1144 leaves it

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- Every refusal the script makes today, it still makes, before it stops the installed app.
- The extras it checks stay `examples` and `openai-compat`: the extra of the distribution keeps its name.

## artifact contract

### Files created

- none

### Files modified

- `scripts/sync-kernel.sh`
- `tests/test_sync_kernel.py`

### Edits

Line numbers are those of `c8944615`.

**`scripts/sync-kernel.sh`**, line 188. Old:

```python
def wheel_provenance(runtime, version):
```

New:

```python
def wheel_packages():
    project = tomllib.loads((KERNEL / "pyproject.toml").read_text())
    return project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]


def bundled_digests(runtime, packages):
    site = site_packages(runtime)
    return {package: package_digest(site / package) for package in packages}


def wheel_provenance(runtime, version):
```

Lines 231–236. Old:

```python
    content = package_digest(site_packages(runtime) / "substrate")
    require(content == refresh["source_content_sha256"] == refresh["installed_content_sha256"]
            == package_digest(KERNEL / "src/substrate"),
            "runtime kernel files differ from the refreshed local source")
    require(package_digest(site_packages(runtime) / "examples") == package_digest(KERNEL / "examples"),
            "runtime examples differ from the local source")
```

New:

```python
    local = {Path(path).name: package_digest(KERNEL / path) for path in wheel_packages()}
    bundled = bundled_digests(runtime, local)
    require(bundled == refresh["packages_sha256"] == local,
            "runtime kernel files differ from the refreshed local source")
```

Line 238. Old:

```python
    source = dict(recorded, releasable=False, source_content_sha256=content,
```

New:

```python
    source = dict(recorded, releasable=False, packages_sha256=bundled,
```

Line 259. Old:

```python
            and package_digest(site_packages(runtime) / "substrate") == source["source_content_sha256"],
```

New:

```python
            and bundled_digests(runtime, source["packages_sha256"]) == source["packages_sha256"],
```

Line 279. Old:

```python
from substrate.models.token_count import count_tokens
```

New:

```python
from substrate_language_models.token_count import count_tokens
```

**`tests/test_sync_kernel.py`**, line 33. Old:

```python
RUNTIME = "Contents/Resources/python"
```

New:

```python
RUNTIME = "Contents/Resources/python"
PACKAGES = ("src/substrate", "src/substrate_language_models", "example_topologies")
```

Lines 90–96. Old:

```python
        write(self.kernel / "pyproject.toml", '[project]\nversion = "2.0.0"')
        package = self.kernel / "src/substrate"
        write(package / "__init__.py", "# current kernel")
        write(self.kernel / "examples/__init__.py", "# current examples")
        write(package / "models/token_count.py", "def count_tokens(_):\n    return 2\n")
        self.kernel_head = commit(self.kernel)
        self.content = digest(package)
```

New:

```python
        wheel = f"[tool.hatch.build.targets.wheel]\npackages = {json.dumps(PACKAGES)}\n"
        write(self.kernel / "pyproject.toml", f'[project]\nversion = "2.0.0"\n{wheel}')
        for path in PACKAGES:
            write(self.kernel / path / "__init__.py", "# current kernel")
        token_count = self.kernel / "src/substrate_language_models/token_count.py"
        write(token_count, "def count_tokens(_):\n    return 2\n")
        self.kernel_head = commit(self.kernel)
        self.content = {Path(path).name: digest(self.kernel / path) for path in PACKAGES}
```

Lines 102–103. Old:

```python
            "source_content_sha256": self.content,
            "installed_content_sha256": self.content,
```

New:

```python
            "packages_sha256": self.content,
```

Lines 178–181. Old:

```python
        shutil.copytree(self.kernel / "src/substrate", runtime / SITE / "substrate")
        shutil.copytree(self.kernel / "examples", runtime / SITE / "examples")
        if self.problem == "source-content":
            write(runtime / SITE / "substrate/__init__.py", "# unexpected file")
```

New:

```python
        for path in PACKAGES:
            shutil.copytree(self.kernel / path, runtime / SITE / Path(path).name)
        if self.problem in self.content:
            write(runtime / SITE / self.problem / "__init__.py", "# unexpected file")
```

Line 409. Old:

```python
    assert source["releasable"] is False and source["source_content_sha256"] == install.content
```

New:

```python
    assert source["releasable"] is False and source["packages_sha256"] == install.content
```

Line 454. Old:

```python
        ("source-content", "differ from the refreshed local source"),
```

New:

```python
        ("substrate", "differ from the refreshed local source"),
        ("example_topologies", "differ from the refreshed local source"),
```

In `test_matching_install_promotes_verified_bundle_and_retains_original`, replace these two compound assertions with their separate field assertions. Old:

```python
    assert (
        info["SubstrateUICommit"] == install.head and info["CFBundleShortVersionString"] == "14.0.0"
    )
```

New:

```python
    assert info["SubstrateUICommit"] == install.head
    assert info["CFBundleShortVersionString"] == "14.0.0"
```

Old:

```python
    assert (
        info["SubstrateKernelVersion"] == "2.0.0" and info["SubstrateKernelReleasable"] == "false"
    )
```

New:

```python
    assert info["SubstrateKernelVersion"] == "2.0.0"
    assert info["SubstrateKernelReleasable"] == "false"
```

Before checks: `uv run --project . ruff format tests/test_sync_kernel.py`.

### Content assertions

- `sh -c '! grep -nE "source_content_sha256|substrate\.models|runtime\) / \"" scripts/sync-kernel.sh'`
- `sh -c 'test "$(grep -c "\"examples\"" scripts/sync-kernel.sh)" -eq 1'` — the extra

### Command exit codes

- `uv run --project . python scripts/check_file_size.py` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/sync-kernel.sh` returns 0
- `uv run --project . ruff check tests/test_sync_kernel.py` returns 0
- `uv run --project . ruff format --check tests/test_sync_kernel.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_sync_kernel.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_sync_kernel.py tests/test_shell_scripts_name_real_modules.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_sync_kernel.py` runs the whole update on disposable bundles, and stops it on a changed file in `substrate` and in `example_topologies`. No test builds or replaces the installed app.

## rules

- 12: the packages come from the wheel's list, and the digests from `package_digest`, as before.
- 16: the digest of a package is held once, under its name.

## done criteria

A bundle whose copy of any package differs from the local source is never installed.

## notes

E5 correction, 2026-12-20: the new fixture brought the test file to 501 formatted lines. Two compound assertions now state their four field checks separately, retaining every condition with clearer failure locations and two fewer formatted lines. The 500-line gate is unchanged and runs explicitly before commit.

`package_digest` and the install script's `content_digest` frame the same bytes in the same order, which the comparison of `substrate` relies on today.

The signed bundle was compared for `substrate` alone. It is now compared for every package.

`KERNEL_SOURCE` held `source_content_sha256`, which nothing but this script read: `git grep source_content_sha256` finds it, the install script and their two tests.

The writer has not run this script or this test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

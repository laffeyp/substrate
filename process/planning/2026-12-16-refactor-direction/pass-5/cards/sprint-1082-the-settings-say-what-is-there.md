---
id: 1082
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1082 — the settings of the project say what is there

## scope

`pyproject.toml` describes the packages, the source distribution and the contracts as they are. The warning filter for a function that no longer exists goes, and the contract that keeps the app out of the packages names the app's modules of today.

## prerequisites

- 1081 (the last card before this one that changes `pyproject.toml`)
- 602, 601 of substrate-ui (`daemon/` is `backend/`, and `launch/` is `backend/applications/`)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What each may import, from the top"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What it is"
- `pyproject.toml`, as card 1081 leaves it
- `tests/test_installed_public_examples.py`, as card 1081 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No dependency, extra, marker, time limit, code of ruff or contract goes.
- The contents of the wheel and of the source distribution do not change. The wheel holds the seven import packages. The source distribution holds them, the tests, the project's files, `research/tests/` and the `README.md` of every folder that has one.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- `tests/test_installed_public_examples.py`, one tuple

### Edits

Each old text stands once in `pyproject.toml`.

1. The comment beside `import-linter`. Old:

```toml
  "import-linter",                  # enforces the F-API-6 cli-imports-only-api contract (below)
```

New:

```toml
  "import-linter",                  # checks the import contracts below
```

2. The source distribution. Old:

```toml
# The sdist carries the package, the examples, the tests and the project files, nothing else. Without
# this list hatch packed everything git tracks, process/runs included: 18,336 assay record files,
# 95 MB compressed, since 1.0.1 (1.0.0's sdist was 1.3 MB; PyPI's default limit is 100 MB).
```

New:

```toml
# The source distribution holds the import packages, the example topologies, the tests and the
# project's files. A pattern without a slash matches in every folder, so research/tests/ is in it
# too, and each README.md. Without this list hatch packs everything git tracks, the records of
# process/runs among them: 95 MB compressed, where PyPI's default limit is 100 MB.
```

The list below the comment stays as it is.

3. The marker of the SWE-bench harness; two lines of its comment go:

```toml
  # `-m "not swebench_harness"`. Restored from the deleted swebench_smoke.py + assay_swebench_smoke.py
  # after Sprint 146 removed them without pytest coverage equivalents (sprint 146a).
```

and this one takes their place:

```toml
  # `-m "not swebench_harness"`.
```

4. The warning filter goes, with its comment:

```toml
# Sprint 173 (F9): elevate the retired heavy topology's DeprecationWarning so any new
# consumer trips CI red. Filter matches by message substring so callers of
# `swebench_solver_topology_with_test_selection` (from anywhere in the tree) escalate to
# error unless the caller opts in with `pytest.warns(DeprecationWarning)` around the site.
# The nine legitimate tests in test_swebench_solver.py + two in test_assay_swebench_suite.py
# were updated to opt-in per site. Every other DeprecationWarning stays a warning.
filterwarnings = [
  "error:swebench_solver_topology_with_test_selection is deprecated:DeprecationWarning",
]
```

5. The comment above the contracts. Old:

```toml
# Exact replacement for Substrate's existing import-linter section.
# Primitive implementations are concrete leaves because producer/view/topology/termination
# now also contain public facades and higher-level helpers. Root/public facades remain
# outside the layer groups, as substrate.__init__ did before. Import chains THROUGH a facade
# still count: core implementations cannot use it to reach a forbidden helper or CLI.
# Runtime contains only core modules and is protected as a complete package.
# Predicate.predicate (Predicate plus the existing completed recipe) and Context are
# intentionally core after extraction; the typed builder only assembles that core representation.
# No generic layering redesign is introduced.
```

New:

```toml
# The modules of a part are named one by one, because producer/, view/, topology/ and termination/
# also hold their faces and the helpers built on the parts. A face stands in no layer, but an import
# chain through one still counts, so a part cannot use it to reach a helper or the command line.
```

6. "public package does not import the examples, private UI or research". Old:

```toml
forbidden_modules = ["example_topologies", "topologies", "launch", "daemon", "server", "orchestration", "research"]
```

New:

```toml
forbidden_modules = ["example_topologies", "topologies", "backend", "command_line", "server", "research"]
```

7. **`tests/test_installed_public_examples.py`**, in `_PROBE`. Old:

```python
for name in (
    "daemon",
    "launch",
    "orchestration",
    "server",
    "substrate_ui",
    "topologies",
):
```

New:

```python
for name in ("backend", "command_line", "server", "substrate_ui", "topologies"):
```

### Content assertions

- `sh -c '! grep -nE "filterwarnings|with_test_selection|sprint 146a|F-API-6|\"(launch|daemon|orchestration)\"|existing import-linter" pyproject.toml'`
- `sh -c '! git grep -n "swebench_solver_topology_with_test_selection" -- "*.py" "*.toml"'`
- The wheel holds the seven packages and its own metadata. The source distribution holds the packages of `src/`, the example topologies and the tests, and no old folder:

```
sh -c 'folder="$(mktemp -d)"; uv build --offline --out-dir "$folder" >/dev/null 2>&1 && uv run --locked --extra dev --python 3.12 python -c "
import sys, tarfile, tomllib, zipfile
from pathlib import Path
folder = Path(sys.argv[1])
stated = tomllib.loads(Path(\"pyproject.toml\").read_text())[\"tool\"][\"hatch\"][\"build\"][\"targets\"][\"wheel\"][\"packages\"]
packages = {Path(package).name for package in stated}
(wheel,), (source,) = folder.glob(\"*.whl\"), folder.glob(\"*.tar.gz\")
tops = {name.split(\"/\")[0] for name in zipfile.ZipFile(wheel).namelist()}
assert {top for top in tops if not top.endswith(\".dist-info\")} == packages, tops
assert packages == {\"substrate\", \"substrate_assays\", \"substrate_command_line\", \"substrate_language_models\", \"substrate_testing\", \"substrate_tools\", \"example_topologies\"}, packages
held = [name.split(\"/\")[1:] for name in tarfile.open(source).getnames()]
assert {parts[1] for parts in held if len(parts) > 1 and parts[0] == \"src\"} == packages - {\"example_topologies\"}
folders = {parts[0] for parts in held if len(parts) > 1}
assert {\"src\", \"example_topologies\", \"tests\"} <= folders, folders
assert \"examples\" not in folders, folders
core = {parts[2] for parts in held if len(parts) > 2 and parts[:2] == [\"src\", \"substrate\"]}
old = {\"cli\", \"conformance\", \"evaluation\", \"examples\", \"installation\", \"models\", \"testing_support\", \"tools\", \"topologies\"}
assert not core & old, core & old
" "$folder"'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_installed_public_examples.py research/tests/swebench/solver/test_swebench_solver.py` returns 0

## observation contract

The test of the installed wheel finds no module of the app in it.

## rules

- 8, as it applies to a setting's description: it says what is there, and tells no history.
- 11: a filter for a function nobody has is deleted.

## done criteria

Every name in `pyproject.toml` is a package, a module, a folder or a tool that exists.

## notes

`import-linter` passes over a forbidden module it cannot find, so a contract that names `daemon` and `launch` would go on passing and keep nothing out. `orchestration` left substrate-ui long before this pass.

The core is one of seven packages the wheel holds: five beside it in `src/`, and `example_topologies/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

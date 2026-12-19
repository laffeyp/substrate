---
id: 012
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 012 — the tool checks and the source distribution take in `examples/`

## scope

In `pyproject.toml` mypy reads `examples/` as it reads the library, the import contracts read it as a second root package, and the source distribution holds it. The contracts say that the library imports no example, that an example imports no command line, and that an example imports no other example but the engine in `conversation/`.

## prerequisites

- 001, 004 (change other lines of `pyproject.toml`)
- 006, 008, 010 (create the modules the checks read)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples" and "Layers"
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No contract loses a module, and no ignore is added for a file of `examples/`.
- The wheel still holds `src/substrate` and nothing else.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

Each old text stands once in the file as cards 001 and 004 leave it. Card 004 adds two lines above them, so the line numbers given are those at `9e291616`.

**`pyproject.toml`**, lines 69–75, the source distribution. Old:

```toml
# The sdist carries the package, its tests and the project files, nothing else. Without this
# list hatch packed everything git tracks, process/runs included: 18,336 assay record files,
# 95 MB compressed, since 1.0.1 (1.0.0's sdist was 1.3 MB; PyPI's default limit is 100 MB).
[tool.hatch.build.targets.sdist]
include = [
  "src/substrate",
  "tests",
```

New:

```toml
# The sdist carries the package, the examples, the tests and the project files, nothing else. Without
# this list hatch packed everything git tracks, process/runs included: 18,336 assay record files,
# 95 MB compressed, since 1.0.1 (1.0.0's sdist was 1.3 MB; PyPI's default limit is 100 MB).
[tool.hatch.build.targets.sdist]
include = [
  "src/substrate",
  "/examples",
  "tests",
```

**`pyproject.toml`**, line 190, under `[tool.mypy]`. Old:

```toml
files = ["src/substrate"]
```

New:

```toml
files = ["src/substrate", "examples"]
```

**`pyproject.toml`**, line 215, under `[tool.importlinter]`. Old:

```toml
root_package = "substrate"
```

New:

```toml
root_packages = ["substrate", "examples"]
```

**`pyproject.toml`**, lines 360–363, the last contract but one. Old:

```toml
name = "public package does not import private UI or research"
type = "forbidden"
source_modules = ["substrate"]
forbidden_modules = ["topologies", "launch", "daemon", "server", "orchestration", "research"]
```

New:

```toml
name = "public package does not import the examples, private UI or research"
type = "forbidden"
source_modules = ["substrate"]
forbidden_modules = ["examples", "topologies", "launch", "daemon", "server", "orchestration", "research"]
```

**`pyproject.toml`**, lines 367–371, the last contract, to the end of the file. Old:

```toml
name = "examples do not import CLI"
type = "forbidden"
source_modules = ["substrate.examples"]
forbidden_modules = ["substrate.cli"]
allow_indirect_imports = true
```

New:

```toml
name = "examples do not import CLI"
type = "forbidden"
source_modules = ["substrate.examples", "examples"]
forbidden_modules = ["substrate.cli"]
allow_indirect_imports = true

[[tool.importlinter.contracts]]
name = "an example imports no other example but the conversation engine"
type = "independence"
modules = ["examples.*"]
ignore_imports = [
  "examples.** -> examples.command_line",
  "examples.** -> examples.prompts",
  "examples.** -> examples.responders",
  "examples.** -> examples.conversation",
  "examples.** -> examples.conversation.**",
]
unmatched_ignore_imports_alerting = "none"
```

### Content assertions

- `grep -q '^files = \["src/substrate", "examples"\]' pyproject.toml`
- `sh -c '! grep -nE "^\"examples" pyproject.toml'`
- `sh -c 'd="$(mktemp -d)" && uv build --sdist --out-dir "$d" . && tar -tzf "$d"/substrate_kernel-2.0.0.tar.gz | grep -q "^substrate_kernel-2.0.0/examples/prompts.py$"'`

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: the contracts state the direction: an example imports the library, and the library imports no example.
- 11: an example's insides are known to no other example.

## done criteria

`mypy` without arguments and `lint-imports` read `examples/` and pass.

## notes

`"/examples"` begins with a slash because hatch reads the list as gitignore patterns; without it the pattern would name every folder called `examples`.

`modules = ["examples.*"]` names each module and package directly under `examples/`, so an example that a later card writes is held by the contract without a change to this file. The five ignored imports are the ones an example may make. `unmatched_ignore_imports_alerting` is `none` because `conversation/` does not exist until the conversations group writes it, and no module imports the shared three until then. A probe on a package of five small modules showed that import-linter 2.11 accepts this form, reports an import of one example by another and of an example by a shared module, and passes the imports the list names.

ruff reads the whole tree and needs no entry. `ci.yml` and `scripts/ci_local.sh` call `mypy`, `ruff check` and `lint-imports` without arguments and install `dev`, so they take in `examples/` through this file and do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

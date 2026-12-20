---
id: 411
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 411 — the app starts the example topologies by their new name

*Committed in substrate-ui.*

## scope

Every import of `examples` and of `substrate.topologies.code_review` becomes one of `example_topologies`, and so do the two packages named in strings to `prompt_environment`. `launch/README.md` and the row of `WORKING_AGREEMENT.md` say where the three topologies are.

## prerequisites

- 1145 (completes the installation checks for the substrate that has the folder)
- 407 (changes the three scripts and one test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `launch/builders.py`
- `scripts/run_best_of_n_verified.py`, `scripts/run_fanout_review.py`, `scripts/run_research_sweep.py`
- `tests/orchestration/applications/test_shipped_manifests.py`
- `launch/README.md`
- `../substrate/examples/prompts.py`, the old path that turned the names of the packages

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each application builds the same class with the same arguments, and its prompts come from the same templates.
- The extra of the distribution in `pyproject.toml` stays `examples`.

## artifact contract

### Files created

- none

### Files modified

- by the command: `launch/builders.py`, the three `scripts/run_*.py`, `substrate_boundary.py`, `tests/orchestration/applications/test_builders.py` and `test_shipped_manifests.py`
- `launch/README.md`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. The imports and the strings:

```
git grep -lzP '^\s*from examples\.|"examples\.[a-z_]+"|\bsubstrate\.topologies\.code_review\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/^(\s*from )examples(?=\.)/$1example_topologies/; s/"examples(?=\.[a-z_]+")/"example_topologies/g; s/\bsubstrate\.topologies\.code_review\b/example_topologies.code_review/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

2. The two documents:

```
perl -pi -e 's#`tests/examples/#`tests/example_topologies/#g; s#`examples/#`example_topologies/#g; s#^`code_review_topology` fed#`CodeReview` fed#' launch/README.md
perl -pi -e 's#\.\./substrate/examples/#../substrate/example_topologies/#g' WORKING_AGREEMENT.md
```

### Content assertions

- `sh -c '! git grep -nP "^\s*(from|import) examples\b|\"examples\.[a-z_]+\"|substrate\.topologies\.code_review" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`
- `sh -c '! grep -nE "[^_]examples/|code_review_topology" launch/README.md'`
- `sh -c 'test "$(grep -o "substrate/example_topologies/" WORKING_AGREEMENT.md | wc -l)" -eq 3'`
- The two packages named in strings hold their templates:

```
uv run --project . python -c '
from example_topologies.prompts import prompt_environment
for package in ("example_topologies.best_of_n_verified", "example_topologies.research_sweep"):
    assert prompt_environment(package).list_templates(), package
'
```

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/run_best_of_n_verified.py --help` returns 0
- `uv run --project . python scripts/run_fanout_review.py --help` returns 0
- `uv run --project . python scripts/run_research_sweep.py --help` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/test_server_applications_223.py tests/test_server_topology_run_225a.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_builders.py` builds the three applications from a run's inputs and runs each to its end with stand-in models. Each of the three scripts prints its help, which imports everything it uses.

## rules

- 12: the app holds no version of the three; it imports the ones substrate installs.

## done criteria

No Python of the app names `examples` or `substrate.topologies.code_review`.

## notes

`prompt_environment` at the old path turned an old package name into the new one. At the new path it does not, so the strings change in the same commit as the import.

Four imports stand inside the functions of `test_shipped_manifests.py`, so the pattern allows spaces before `from`.

`launch/README.md` still tells of a `delegate` tool at a path the code has left, and of sprints. The group `backend` moves the file and brings it up to date.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One command and the documents that name the folder, one concept.

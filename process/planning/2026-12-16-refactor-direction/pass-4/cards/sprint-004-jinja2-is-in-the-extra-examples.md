---
id: 004
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 004 — Jinja2 is in the optional extra `examples`, and in `dev`

## scope

`pyproject.toml` declares the optional extra `examples` with Jinja2 and adds Jinja2 to `dev`, which every check installs. `uv.lock` records both. The library's own dependencies do not change.

## prerequisites

- 001 (changes other lines of `pyproject.toml`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4, "The established way"
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `[project] dependencies` is unchanged, so the installed package does not need Jinja2.
- No package already in `uv.lock` changes its version.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- `uv.lock`, written by `uv lock`

### Edits

Line numbers are those of the file at `9e291616`; card 001 changes no line above 225.

**`pyproject.toml`**, lines 49–51. Old:

```toml
  "httpx",                          # so dev + CI type-check/test the [openai-compat] reference adapter
]
openai-compat = ["httpx"]           # optional extra; kernel imports none of these
```

New:

```toml
  "httpx",                          # so dev + CI type-check/test the [openai-compat] reference adapter
  "jinja2>=3.1",
]
examples = ["jinja2>=3.1"]
openai-compat = ["httpx"]           # optional extra; kernel imports none of these
```

**`uv.lock`**: run `uv lock` from the root of the repository. It adds the packages `jinja2` and `markupsafe`, and in the entry of `substrate-kernel` the extra `examples`, the line for `jinja2` in `dev`, and the two requirements. No line of the lock is typed by hand.

### Content assertions

- `grep -q '^name = "jinja2"' uv.lock`
- `grep -q '^provides-extras = \["dev", "examples", "openai-compat", "swebench"\]' uv.lock`
- `sh -c '! git diff HEAD -- uv.lock | grep -E "^-version"'`

### Command exit codes

- `uv lock` returns 0
- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "from jinja2 import ChoiceLoader, Environment, PackageLoader, StrictUndefined, select_autoescape"` returns 0
- `uv run --locked --extra examples --isolated --python 3.12 python -c "import jinja2, substrate"` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: Jinja2 is the established template library, and the plan names it.

## done criteria

A checkout installed with `--extra examples`, or with `--extra dev`, imports Jinja2; one installed with neither does not need it.

## notes

`dev` repeats the requirement because that is how the project writes `httpx`, which is in `dev` and in `openai-compat`. The floor is 3.1, the release line that Jinja2's documentation describes; 3.1.6 is what resolved on 2026-12-19. `uv lock` needs the network once, for the two new packages.

The old text is the only place the project lists `httpx`. The order of the extras is alphabetical in the lock because uv writes it so.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

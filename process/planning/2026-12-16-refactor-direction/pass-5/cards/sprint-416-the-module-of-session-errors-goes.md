---
id: 416
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 416 — the module `session_errors` goes

*Committed in substrate-ui.*

## scope

The two route modules and the four tests that import `session_errors` take each word from its home. The file goes, with every setting that names it.

## prerequisites

- 415 (gives each word its home)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `session_errors.py`, as card 415 leaves it
- `daemon/sessions/routes_end.py`, `daemon/sessions/routes_turn.py`
- `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`
- `scripts/check_complexity.py`, `scripts/check_dead_code.py`, `scripts/mutate_changed.sh`
- `tests/test_observation_tool.py`
- `WORKING_AGREEMENT.md`, "Dependency policy"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No answer of the daemon changes.
- Every other module the settings name stays in them.

## artifact contract

### Files created

- none

### Files modified

- `session_errors.py`, removed
- by the command: `daemon/sessions/routes_end.py` and `routes_turn.py`, `tests/test_damage_inside_a_record.py`, `test_server_piece_b_review_folds.py`, `test_server_session_410_after_end.py` and `test_server_session_delete.py`
- the settings that name the file: `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`, `scripts/check_complexity.py`, `scripts/check_dead_code.py`, `scripts/mutate_changed.sh`, `tests/test_observation_tool.py`
- `WORKING_AGREEMENT.md`, two paragraphs

### Edits

1. The importers:

```
perl -pi -e 's/\bfrom session_errors import RECORD_TORN\b/from daemon.exchange import RECORD_TORN/; s/\bfrom session_errors import\b/from daemon.sessions.lifecycle import/' daemon/sessions/routes_end.py daemon/sessions/routes_turn.py tests/test_damage_inside_a_record.py tests/test_server_piece_b_review_folds.py tests/test_server_session_410_after_end.py tests/test_server_session_delete.py
git rm session_errors.py
```

2. The settings, where the name has a line of its own: twice in `electron-builder.config.js`, once in each of the others:

```
perl -ni -e 'print unless /^\s*"?session_errors\.py"?,?\s*$/' electron-builder.config.js .jscpd.json setup.cfg scripts/check_complexity.py scripts/check_dead_code.py
```

**`tests/test_observation_tool.py`**, line 25. Old:

```python
COPIED_FILES = ("server.py", "substrate_boundary.py", "session_errors.py", "signals_gen.py")
```

New:

```python
COPIED_FILES = ("server.py", "substrate_boundary.py", "signals_gen.py")
```

**`scripts/mutate_changed.sh`**, lines 19–20. Old:

```bash
# mutants no test killed. mutmut 3 mutates the bodies of functions only, so a file with no function (a module of
# constants, such as session_errors.py) yields no mutants. server.py is not mutated (see setup.cfg).
```

New:

```bash
# mutants no test killed. mutmut 3 mutates the bodies of functions only, so a file with no function (a module of
# constants) yields no mutants. server.py is not mutated (see setup.cfg).
```

Lines 77–78. Old:

```bash
    # mutmut names a mutant <module path with dots>.x_<function>__mutmut_<n>: scripts/gen_kinds.py is
    # scripts.gen_kinds.*, session_errors.py is session_errors.* (mutmut README, "Wildcards for testing mutants").
```

New:

```bash
    # mutmut names a mutant <module path with dots>.x_<function>__mutmut_<n>: scripts/gen_kinds.py is
    # scripts.gen_kinds.*, demo_topologies.py is demo_topologies.* (mutmut README, "Wildcards for testing mutants").
```

**`WORKING_AGREEMENT.md`**: the three prose replacements below are inline substrings of their paragraphs. Replace each quoted substring once, excluding the fence's trailing newline, and preserve the rest of each paragraph. In "Dead-code detection, Python". Old:

```
`command_line/`, `session_errors.py`, `demo_topologies.py`, `substrate_boundary.py`,
```

New:

```
`command_line/`, `demo_topologies.py`, `substrate_boundary.py`,
```

In "Mutation testing, Python". Old:

```
`source_paths` names `session_errors.py`, `demo_topologies.py`,
```

New:

```
`source_paths` names `demo_topologies.py`,
```

Old:

```
so `session_errors.py`, which holds string constants and one re-export, has no mutants: `mutmut run "session_errors*"` stops with
```

New:

```
so a module of constants has no mutants: `mutmut run` on one stops with
```

### Content assertions

- `test ! -e session_errors.py`
- `sh -c '! git grep -n "session_errors" -- ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures" ":(exclude)BLACKBOARD.md" ":(exclude)tests/orchestration/session/test_session_errors_name_the_value.py"'`
- `node -e 'const built = require("./electron-builder.config.js"); for (const list of [built.asarUnpack, built.files]) if (!list.includes("server.py") || !list.includes("substrate_boundary.py")) process.exit(1)'`
- `python3 -c 'import json; assert "demo_topologies.py" in json.load(open(".jscpd.json"))["path"]'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/mutate_changed.sh` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_damage_inside_a_record.py tests/test_server_piece_b_review_folds.py tests/test_server_session_410_after_end.py tests/test_server_session_delete.py tests/test_server_session_end.py tests/test_server_session_turn.py tests/test_check_complexity.py tests/test_check_dead_code.py tests/test_observation_tool.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_observation_tool.py` starts a daemon from a copy of the checkout that holds no `session_errors.py`, and plays a session against it. The packaged app is built at the close of the pass.

## rules

- 11: code nobody uses is deleted.
- 7: each word is read from the module it configures.

## done criteria

Nothing in the app names `session_errors`.

## notes

`SESSION_ENDED_MID_DELEGATE` had no importer through this module. It stays in `delegate_tool.py`, its home.

`tests/orchestration/session/test_session_errors_name_the_value.py` bears the words in its name and has nothing to do with the module.

`BLACKBOARD.md` and the records of `process/` are history and stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module removed, with what names it: one concept.

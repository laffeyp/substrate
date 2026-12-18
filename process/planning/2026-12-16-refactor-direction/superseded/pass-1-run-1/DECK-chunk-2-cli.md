# DECK: pass 1, chunk 2 — `src/substrate/cli/`

*2026-12-17. Checklist items A, B4 and C for the 13 tracked files under `src/substrate/cli/`. Written against substrate `fbddbee4` (cards 001–228 applied). Card block 429–458; seven cards written, 429–435; 436–458 unused. Every card was typed by this supervisor; no program wrote any card text, and no other agent was started. No source file was edited and nothing was committed.*

## Files read

In full, at `fbddbee4`:

- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `pass-1/CHUNKS.md`
- `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`
- all 13 files: `src/substrate/cli/__init__.py`, `_common.py`, `conformance.py`, `inspect.py`, `install.py`, `interpreter.py`, `narrate.py`, `replay.py`, `resume.py`, `run.py`, `stats.py`, `tail.py`, `validate.py`

In part, each for one fact:

- `pass-1/DECK-chunk-1.md` lines 1–55, 431–451 ("Settled"), 743–766.
- `pass-1/cards/sprint-228-tool-bytes-helper-docstring.md`, whole, as the form of a docstring card.
- `src/substrate/installation/__init__.py` (2 lines) and `installation/home.py` lines 1–11: whether `interpreter.py` belongs there (Settled S4).
- `pyproject.toml`, grep for `cli|ruff|W505|line-length|[tool.mypy]`: line 64 (`substrate = "substrate.cli:main"`), line 127 (`line-length = 100`), line 138 (`W505`).
- `process/WORKING_AGREEMENT.md:111` (via the importer search): `substrate.cli.interpreter` and `tests/command_line/test_python_home.py`.

## Inventory

Every command ran from `substrate/` at `fbddbee4`.

**A. Empty or header/docstring-only `__init__.py`, zero-byte files, `__init__.py` without `__all__`.**

```
git ls-files src/substrate/cli | xargs wc -c | sort -n | head -3
     963 src/substrate/cli/stats.py
    1343 src/substrate/cli/__init__.py
    1532 src/substrate/cli/interpreter.py
git ls-files 'src/substrate/cli/*__init__.py' | xargs grep -LE '^__all__'
src/substrate/cli/__init__.py
```

No zero-byte file. One instance: `cli/__init__.py` imports (lines 9–12, 36–47) but has no `__all__` (card 429).

**B. Module docstrings citing sprint, stage, round, wave, §, decision, amendment, a spec or process id, or naming a path that does not exist; or not opening with one plain sentence.**

```
for f in $(git ls-files 'src/substrate/cli/*.py'); do python3 -c "import ast;d=ast.get_docstring(ast.parse(open('$f').read()));print('$f',repr(d.splitlines()[0]) if d else None, len(d.splitlines()) if d else 0)"; done
for f in $(git ls-files 'src/substrate/cli/*.py'); do python3 -c "import ast,re;d=ast.get_docstring(ast.parse(open('$f').read())) or '';m=re.findall(r'(?i)stage [0-9]|sprint [0-9]|§|round [0-9]|wave [0-9]|decision|amendment|r[0-9]+:|\bK[0-9]+\b|F-[A-Z]+-[0-9]+|\bF[0-9]+\b',d);print('$f',m) if m else None"; done
git grep -nE '`[^`]*\.(js|ts|py|toml|md)`' -- src/substrate/cli ; ls ../substrate-ui/electron/main.js
```

Output, first lines and matches:

| File | Docstring line 1 | Match | Instance | Card |
|---|---|---|---|---|
| `__init__.py` | "The `substrate` command: the kernel's verbs over a run record." | — | none (plain sentence) | — |
| `_common.py` | "Helpers shared by the command modules: … `path.py:attribute`" (2 lines, one sentence) | — | none (Settled S5) | — |
| `conformance.py` | "`substrate conformance` (F-CLI-4)." | `F-CLI-4` | yes | 430 |
| `inspect.py` | "`substrate inspect` (design §5.3)." | `§` | yes | 430 |
| `install.py` | "`substrate install` (K343)." | `K343` | yes | 431 |
| `interpreter.py` | "The app's own Python interpreter and the processes it starts ()." (10 lines) | `F10`; empty `()`; path `electron/main.js` (line 6), absent from both repositories (`ls` prints "No such file or directory") | yes | 435 |
| `narrate.py` | "`substrate narrate`." | — | yes, not a sentence | 431 |
| `replay.py` | "`substrate replay` (F-CLI-2)." | `F-CLI-2` | yes | 432 |
| `resume.py` | "`substrate resume`." | — | yes, not a sentence | 432 |
| `run.py` | "`substrate run` (F-CLI-1)." | `F-CLI-1` | yes | 433 |
| `stats.py` | "`substrate stats`." | — | yes, not a sentence | 433 |
| `tail.py` | "`substrate tail` (F-CLI-5)." | `F-CLI-5` | yes | 434 |
| `validate.py` | "`substrate validate` (F-CLI-3)." | `F-CLI-3` | yes | 434 |

Found by reading, not by the search (A4): the function docstrings that click prints as `--help` cite `F-CLI-n`, `product §7`, `spec amendment A1.1` (`conformance.py:24-30`), `design §5.3` (`inspect.py:45`), `Wave 14` (`narrate.py:32`), `design §6` (`resume.py:59`), `F-PERS-4` (`run.py:68`), `§6.4 / §3.8` (`stats.py:25`); and `conformance.py:33,37,38,52` print `product §7` and `A1.1` at run time. Not instances of the module-docstring concern (Settled S3).

**C. Exception classes outside an exceptions module.**

```
git grep -nE '^\s*class \w+\((\w+\.)?\w*(Error|Exception)\b' -- src/substrate/cli   # exit 1, no output
git grep -nE '^\s*class ' -- src/substrate/cli
src/substrate/cli/__init__.py:15:class RecordReadingGroup(click.Group):
```

None. The one class is a click group.

**D. Part code outside its part's home.** By reading all 13 files: the twelve command modules and `_common.py` hold command-line code only; they import the parts and the record, and define none. `interpreter.py` holds no part code and no command-line code (Settled S4). No instance.

**E. Naming against PEP 8.**

```
git grep -nE '^\s*(def|class) [a-z_]*[A-Z]|^\s*def [A-Z]|^[a-z][a-zA-Z0-9]*[A-Z]\w* =' -- src/substrate/cli
src/substrate/cli/__init__.py:15:class RecordReadingGroup(click.Group):
```

The hit is a CapWords class name, as PEP 8 asks. By reading: constants are upper case (`EXIT_*`, `OWN_PYTHONHOME`, `_INSTALL_MARK`), functions and variables lower case with underscores. The underscore names of `_common.py` that sibling modules import are Settled S6. No instance. The exception names `ProducerNotFound` and `SequenceOutOfRange` that `inspect.py:11` imports lack PEP 8's "Error" suffix, but they are defined in `src/substrate/exceptions.py` (chunk 1) and are public names, which pass 1 keeps unchanged.

**Baseline probes (checks, not card text).** At `fbddbee4`: `python -m pytest tests/command_line tests/agents/patterns/test_coding_gate_python_home.py -q` → `43 passed`; `ruff check src/substrate/cli` → exit 0; `ruff format --check src/substrate/cli` → exit 0; `mypy src/substrate/cli` → "Success: no issues found in 13 source files". A scratch file in the session scratchpad, with `__all__` between `from __future__` and `import click`, raised no E402 under the repository's ruff configuration (only F401 on the probe's own unused imports), which grounds the placement in 429. `awk '{print length($0)}'` over the eleven new docstring lines, typed by hand into a scratch file, gave 86–97 columns, under W505's 100.

## The cards, in order

| Card | Slug | Kind | Files | Prerequisites |
|---|---|---|---|---|
| 429 | `cli-init-states-main` | fold (package statement) | `src/substrate/cli/__init__.py` | none |
| 430 | `describe-cli-conformance-and-inspect` | fold (docstring) | `cli/conformance.py`, `cli/inspect.py` | none |
| 431 | `describe-cli-install-and-narrate` | fold (docstring) | `cli/install.py`, `cli/narrate.py` | none |
| 432 | `describe-cli-replay-and-resume` | fold (docstring) | `cli/replay.py`, `cli/resume.py` | none |
| 433 | `describe-cli-run-and-stats` | fold (docstring) | `cli/run.py`, `cli/stats.py` | none |
| 434 | `describe-cli-tail-and-validate` | fold (docstring) | `cli/tail.py`, `cli/validate.py` | none |
| 435 | `describe-cli-interpreter` | fold (docstring) | `cli/interpreter.py` | none |

No card moves a module or a class, so no importer is retargeted. The cards are independent; each touches different files.

## Coverage

| Instance | Card |
|---|---|
| A: `cli/__init__.py` without `__all__` | 429 |
| B: `conformance.py:3`, `inspect.py:3` | 430 |
| B: `install.py:3`, `narrate.py:3` | 431 |
| B: `replay.py:3`, `resume.py:3` | 432 |
| B: `run.py:3`, `stats.py:3` | 433 |
| B: `tail.py:3`, `validate.py:3` | 434 |
| B: `interpreter.py:3-13` | 435 |

Twelve instances, seven cards, each instance on exactly one card.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record.

- **S1. `cli/__init__.py` states `main` only.** Decision: `__all__ = ["main"]`, placed after `from __future__ import annotations`. Grounds: project — the plan, "a folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`"; `main` is the one name imported from outside (`pyproject.toml:64`, `src/substrate/__main__.py:6`, five test modules), and `RecordReadingGroup` has no user outside the file; SDD — hard rule 6; practice — PEP 8, "Public and internal interfaces" (`__all__`) and "Module Level Dunder Names" (after the docstring and `__future__` imports, before other imports). Revisit in pass 4, which settles what the CLI is for (comment 16).
- **S2. The new module docstrings say "Defines `substrate X`, which …".** Decision: one sentence naming the command and what it does, no spec or process id. Grounds: project — the plan's gate, "every module docstring opens with one plain sentence", and chunk-1 Settled 9; SDD — n/a; practice — PEP 257, a one-line summary. A bare "`substrate narrate`." is a noun phrase, not a sentence, so `narrate.py`, `resume.py` and `stats.py` are instances too. Revisit never.
- **S3. Command function docstrings are not changed in pass 1.** Decision: the click commands' docstrings and printed strings that cite spec ids keep their text. Grounds: project — the plan's concern is "module docstrings" (`ast.get_docstring` of each module), and pass 1 is "behavior unchanged"; click prints a command's docstring as its `--help`, which `tests/command_line` reads, so changing it is a change of output; SDD — one concept per card; practice — click documentation, "Documenting Scripts": the help text is the function's docstring. Revisit in pass 4, where the CLI's place is decided.
- **S4. `cli/interpreter.py` stays where it is in pass 1.** Decision: not moved. Grounds: project — it is neither part code nor command-line code, and no plan row names it; `installation/` (another second-half package) holds `substrate_home` for `SUBSTRATE_HOME`, a different concern; its one product user is substrate-ui `daemon/app_state.py:18`, and `process/WORKING_AGREEMENT.md:111` records it as going to substrate-ui; the plan keeps every path substrate-ui imports until pass 5, and chunk-1 Settled 12 changes no substrate-ui file in pass 1; SDD — hard rule 6; practice — Fowler, parallel change: callers move after the new home exists. Revisit in pass 5, with substrate-ui's backend layout.
- **S5. `_common.py`'s docstring stays.** Decision: not changed. Grounds: project — it opens with one plain sentence and cites nothing; it wraps to two lines at 100 columns, which W505 enforces; SDD — B2 gives cards only to instances; practice — PEP 257 asks a summary to fit one line, but the pass-1 gate asks for one plain sentence, which it is. Revisit if the gate is made "one line".
- **S6. The underscore names of `_common.py` keep their underscores.** Decision: `_err`, `_load_attr`, `_format_event_line`, `_producer_label`, `_failure_summary`, `_FAILURE_KINDS`, `_run_maybe_tailing`, `_resume_maybe_tailing`, `_resolve_version` are not renamed. Grounds: project — tests import `substrate.cli._common` (`tests/command_line/test_command_line.py:13`, `test_failure_surfacing.py:20`, `tests/examples/test_topology_pressure.py:22`); SDD — B2; practice — PEP 8: "_single_leading_underscore: weak 'internal use' indicator" and "an interface is also considered internal if any containing namespace … is considered internal"; the names are internal to the `cli` package, so the underscore is redundant, not against PEP 8. Revisit never.

## Cross-package

No card moves a module or class, so no importer in another second-half package is retargeted. Items for other chunks' supervisors:

- `research/assay/coding.py:37` imports `substrate.cli.interpreter.own_interpreter_env`; `tests/support/python_home.py:7`, `tests/command_line/test_python_home.py:8`, `tests/agents/patterns/test_coding_gate_python_home.py:12` import from the same module. If the `installation` supervisor moves the interpreter module (Settled S4 says pass 1 does not), these and substrate-ui `daemon/app_state.py:18` follow.
- `pyproject.toml:192,242,261,269,276,290` name `substrate.cli` in import-linter contracts; no card here changes them.
- The `conformance` package's supervisor owns `src/substrate/conformance/report.py`, which `cli/conformance.py:12` imports by name `run_conformance`; a rename there retargets that line.
- The `record` package's supervisor: `cli/_common.py:19-20`, `inspect.py:12-18`, `narrate.py:9-10`, `replay.py:11-12`, `stats.py:11`, `tail.py:13-14` import `substrate.record.live`, `record_reader`, `projections.provenance`, `projections.divergence`, `projections.narration`, `replay`, `sidecar`. A move in `record/` retargets these lines, as that deck's cards.

## Checklist C on cards 429–435

- C1: each scope names one change and one checkable property.
- C2: every template section is filled; signal contract "None — behavior-preserving".
- C3: 429 and 435 change one file, 430–434 two; one concept each.
- C4: exact old and new lines are given, read from the files at `fbddbee4`.
- C5: no card creates a path.
- C6: every named file and test exists at `fbddbee4`.
- C7: content assertions are `sed`, `wc`, `grep` and `python -c`.
- C8: each card runs `ruff check`, `ruff format --check` and `mypy` on its changed files and the tests covering them (`tests/command_line`; for 435 the two Python-home tests).
- C9: no record changes by design.
- C11: every check passes on exit 0; none records a count of findings.
- C12: no test is removed or skipped.

# DECK: pass 1, chunk 2 — `src/substrate/tools/`

*2026-12-17. Checklist items A, B4 and C for the ten tracked files under `src/substrate/tools/`. Written against substrate `fbddbee4` (cards 001–228 carried out) and substrate-ui at its current HEAD. Card numbers 459–467 of the block 459–478; 468–478 are unused. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. `process/BLACKBOARD.md` was not written; the settlements below are the record.*

## Files read

In full: `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`, `pass-1/CHUNKS.md`; the ten chunk files (`src/substrate/tools/__init__.py`, `background_tasks.py`, `file_tools.py`, `image_tools.py`, `record_tools.py`, `shell_tool.py`, `suite.py`, `tool.py`, `tool_arguments.py`, `web_tools.py`); the files cards change outside the chunk: `tests/agents/tools/test_walking_tools_bounded.py` (48 lines) and `process/WORKING_AGREEMENT.md` (413 lines).

In part, each for the facts named: `pass-1/DECK-chunk-1.md` lines 1–50, 431–451 ("Settled" 1–16) and 743–765; `pass-1/cards/sprint-150-*.md` (the card form); `src/substrate/topology/exceptions.py` lines 1–12 (the form of a package exceptions module); `pyproject.toml` lines 125–160 (ruff and mypy settings) and 235–270 (import-linter contracts naming `substrate.tools`).

## Inventory

Every command ran from the substrate root at `fbddbee4`.

### A. Empty files, and `__init__.py` without an import and an `__all__`

```
for f in $(git ls-files 'src/substrate/tools/*'); do [ -s $f ] || echo ZERO $f; done
grep -LE '^(import|from) ' src/substrate/tools/__init__.py
grep -c __all__ src/substrate/tools/__init__.py
```

Output: no ZERO line; `src/substrate/tools/__init__.py`; `0`.

| # | Path:line | What is there | Card |
|---|---|---|---|
| A1 | `src/substrate/tools/__init__.py:3` | header plus one docstring line, no import, no `__all__` | 466 |

### B. Module docstrings: missing, citing sprint/stage/round/§/decision/amendment, or naming missing paths

```
uv run --locked --python 3.12 python -c "
import ast,glob,re
for f in sorted(glob.glob('src/substrate/tools/*.py')):
    d=ast.get_docstring(ast.parse(open(f).read()))
    print(f, repr((d or 'NONE')[:90]), bool(re.search(r'(?i)stage [0-9]|sprint|§|round [0-9]|decision|amendment|r[0-9]+:|\(\)|\.md|substrate\.agents',d or '')))"
git ls-files | grep -i 'RESEARCH-2026-10-02'
```

Output (abridged to the verdicts): `__init__.py` True (`substrate.agents.tools: …`); `background_tasks.py` True (`Supervised background commands for the bash tool (). …`); `record_tools.py` False; `file_tools.py`, `image_tools.py`, `shell_tool.py`, `suite.py`, `tool.py`, `tool_arguments.py`, `web_tools.py` NONE. The `git ls-files` search prints nothing.

| # | Path:line | What is there | Card |
|---|---|---|---|
| B1 | `__init__.py:3` | names `substrate.agents.tools`, which does not exist | 466 |
| B2 | `background_tasks.py:3` | `()` left where a sprint reference was removed | 462 |
| B3 | `background_tasks.py:9-10` | "Research and decisions: RESEARCH-2026-10-02-background-commands.md", a file the repository does not track | 462 |
| B4 | `tool.py` | no module docstring | 459 |
| B5 | `tool_arguments.py` | no module docstring | 459 |
| B6 | `file_tools.py` | no module docstring | 460 |
| B7 | `image_tools.py` | no module docstring | 460 |
| B8 | `shell_tool.py` | no module docstring | 461 |
| B9 | `web_tools.py` | no module docstring | 461 |
| B10 | `suite.py` | no module docstring | 462 |

`record_tools.py:3-6` opens "The `inspect_record` tool: a model reads any record, a page at a time." and cites nothing; not an instance.

### C. Exception classes outside an exceptions module

```
git grep -nE '^class \w+\((\w*Exception|\w*Error)\)' -- src/substrate/tools
git grep -n ToolCancelled
(cd ../substrate-ui && git grep -n ToolCancelled -- '*.py')
```

The first search, with `\w` unsupported by `git grep -E`, printed nothing; reading the ten files found the one instance, and the second search confirms it: `src/substrate/tools/tool.py:69:class ToolCancelled(Exception):`. Its importers: `src/substrate/tools/file_tools.py:13`, `tests/agents/tools/test_walking_tools_bounded.py:13`; the registry `process/WORKING_AGREEMENT.md:141` names it. `harness/fixtures/code/tools.py:249` declares an unrelated class of the same name (a fixture, untouched); `process/archive/…` is history. substrate-ui: nothing.

| # | Path:line | What is there | Card |
|---|---|---|---|
| C1 | `tool.py:69-70` | `class ToolCancelled(Exception)` | 463 (move), 464 (retarget), 465 (remove), 467 (registry) |

### D. Part code outside its part's home

Found by reading the ten files: none. No module declares or folds a Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy or run-record piece. `image_tools.py:24` imports `substrate.record.blobstore.BlobStore` and `record_tools.py` imports record projections; both use the run record, neither holds its code.

### E. Naming against PEP 8

```
git grep -nE '^\s*(def|class) [a-z_]*[A-Z]|^\s*def [A-Z]' -- src/substrate/tools
```

Output: the 21 class statements of the ten files, every one CapWords (`TaskStatus`, `Task`, `TaskTable`, `ReadFile`, `ListDir`, `Glob`, `Grep`, `EditFile`, `WriteFile`, `ReadImage`, `FetchUrlImage`, `InspectRecordArgs`, `Bash`, `BashOutput`, `BashStop`, `BashTasks`, `_ProgressReporter`, `ToolContext`, `Tool`, `ToolCancelled`, `WebFetch`); no function name with a capital. Reading found the module constants upper case and the functions lower case with underscores. The one candidate, `ToolCancelled` without the suffix `Error`, is settled as not an instance (T3).

### Tests covering the tools files

```
for m in tool suite file_tools image_tools shell_tool web_tools tool_arguments background_tasks; do
  echo "## $m: $(git grep -lE "substrate\.tools\.$m([^_a-z]|$)|from substrate\.tools import .*$m" -- tests research | tr '\n' ' ')"; done
```

Every test file printed lies under `tests/agents/tools/` or `tests/agents/tool_loop/` (the other hits are helpers in `tests/support/` and `research/`, which those tests import). `uv run --locked --extra dev --python 3.12 pytest -q tests/agents/tools tests/agents/tool_loop`: 315 passed in 13.21 s. Each card runs these two folders.

### Probes (typed by hand; no card text came from them)

- `ruff check`, `ruff format --check` on `src/substrate/tools` and the test file, and `mypy` on the ten files: all exit 0 at `fbddbee4`.
- The text of card 466's `__init__.py` and of card 463's `exceptions.py`, typed into `/private/tmp/claude-501/s/908587274468/scratchpad/`, piped to `ruff check --stdin-filename <the target path> -` and `ruff format --check --stdin-filename …`: exit 0.
- A 150-character docstring line on `tool.py` piped the same way fails W505 (`max-doc-length = 100`); every docstring in the cards is 100 characters or fewer (`awk '{print length($0)}'` over the typed sentences: 97, 89, 100, 81, 98, 97, 85, 100, 99, 46).
- `python -c "import substrate.tools.suite, substrate.tools.tool, substrate.tools.record_tools, substrate.topologies.tool_loop.topology, substrate.testing_support.tool_arguments"` prints `ok`.

### Order

Leaves first, by the package's import graph: `tool.py` and `tool_arguments.py` are imported by the rest; `exceptions.py` is created before its importers move; `__init__.py`, which imports `tool`, `exceptions` and `suite`, comes last of the source cards. Docstring cards come before the move so that cards 463–465 quote each file once its docstring line is in place.

## The cards, in order

| Card | Slug | Kind | Files | Prerequisites |
|---|---|---|---|---|
| 459 | tool-and-tool-arguments-docstrings | fold (docstring) | `tools/tool.py`, `tools/tool_arguments.py` | none |
| 460 | file-and-image-tools-docstrings | fold (docstring) | `tools/file_tools.py`, `tools/image_tools.py` | 459 |
| 461 | shell-and-web-tools-docstrings | fold (docstring) | `tools/shell_tool.py`, `tools/web_tools.py` | 460 |
| 462 | suite-and-background-tasks-docstrings | fold (docstring) | `tools/suite.py`, `tools/background_tasks.py` | 461 |
| 463 | tools-exceptions-module | move | `tools/exceptions.py` (new), `tools/tool.py` | 459 |
| 464 | tool-cancelled-importers-retarget | retarget | `tools/file_tools.py`, `tests/agents/tools/test_walking_tools_bounded.py` | 460, 463 |
| 465 | tool-cancelled-reexport-removed | remove | `tools/tool.py` | 463, 464 |
| 466 | tools-init-states-its-parts | fold (package statement) | `tools/__init__.py` | 463, 465 |
| 467 | registry-tool-cancelled-home | fold (registry row) | `process/WORKING_AGREEMENT.md` | 465 |

`tools/` is `src/substrate/tools/`. Cards are in `pass-1/cards/sprint-NNN-<slug>.md`. Numbers 468–478 are not used.

## Coverage

| Instance | Card |
|---|---|
| A1 | 466 |
| B1 | 466 |
| B2, B3 | 462 |
| B4, B5 | 459 |
| B6, B7 | 460 |
| B8, B9 | 461 |
| B10 | 462 |
| C1 | 463, 464, 465, 467 (one chain: move, retarget, remove, registry) |

No instance is covered twice; categories D and E have none.

## Cross-package

No card moves a name that a file in another second-half package imports. `ToolCancelled` is imported only inside `tools/` and by one test.

Card 466 makes `import substrate.tools.<any module>` also load `substrate.tools.suite` and its five modules. These importers in other second-half packages are affected, though none changes: `testing_support/calculator.py:11`, `testing_support/tool_arguments.py:23-24`, `topologies/coding_flow/gate.py:28`, `topologies/tool_loop/model_step.py:13-14`, `topologies/tool_loop/tool_runner.py:14,21`, `topologies/tool_loop/topology.py:24` (`git grep -nE 'substrate\.tools|from \.+tools' -- 'src/*.py'`). Card 466's content assertion imports the three entry points among them.

## Settled

Each settled on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record"; chunk 1's Settled 1–16 bind and are not repeated.

- **T1. What `tools/__init__.py` states.** Decision: `LIBRARY_TOOL_NAMES`, `Tool`, `ToolCancelled`, `ToolContext` and `file_and_shell_suite`; `record_tools.make_inspect_record` and the per-tool functions and Structs are left to their modules. Grounds: project — the plan, "a folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`", and the registry rows 141 and 151 name these as what a tool is and the suite callers build; `record_tools.py` imports `substrate.models.token_count` and four record projections, so stating it would make every `import substrate.tools.tool` load the model and record packages; SDD — behavior unchanged; practice — httpx's `__init__.py` re-exports its public names under one `__all__` (the plan's source), PEP 8 on `__all__`. Revisit when pass 3 or 4 changes what a tool is.
- **T2. `tools/exceptions.py`.** Decision: the package gets its own exceptions module, and `ToolCancelled` derives from `Exception` as now, not from `SubstrateError`. Grounds: project — chunk 1 Settled 4, one exceptions module per package, in the form of `topology/exceptions.py`; behavior unchanged, and `except SubstrateError` sites would start catching a cancellation if the base changed; SDD — hard rule 7; practice — requests `exceptions.py`, httpx `_exceptions.py`. Revisit never.
- **T3. `ToolCancelled` is not renamed.** Decision: kept. Grounds: project — pass 1 keeps public names; practice — PEP 8, "use the suffix 'Error' on your exception names (if the exception actually is an error)"; a cancellation is a control-flow signal, as the standard library's `KeyboardInterrupt` and `StopIteration` carry no `Error`. Revisit never.
- **T4. Two docstring files a card.** Decision: the seven files without a docstring and the one with a stale docstring are carried two a card (459–462). Grounds: project — chunk 1's cards 154–228 did the same; SDD — hard rule 6 (two files, one concept); practice — PEP 257. Revisit never.
- **T5. The pass-1 gate check.** Decision: no card here adds the commit-hook or CI check for empty files and `__init__.py` statements. Grounds: chunk 1 Settled 14; the check cannot pass until every second-half package conforms. Revisit at the close of pass 1.

## Left outside the cards

- The registry rows 141–152 and 206 of `process/WORKING_AGREEMENT.md` give the tools' home as `substrate/agents/tools/…`, a path that no longer exists. None of this pass's concerns covers a registry path; card 467 changes only what its move forces.
- Function-local imports (`image_tools.py:24-27`, `shell_tool.py:42-43`, `:64`, `file_tools.py:91-92`, `:109`) are import placement, not naming, and no pass-1 concern covers them.

The deck holds 9 cards (459–467).

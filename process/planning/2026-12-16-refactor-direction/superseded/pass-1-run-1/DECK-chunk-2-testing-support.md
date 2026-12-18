# DECK: pass 1, chunk 2 — `src/substrate/testing_support/`

*2026-12-17. Checklist items A, B4 and C, for the 17 tracked files under `src/substrate/testing_support/`. Written against substrate `fbddbee4` (cards 001–228 built and committed). Card block 309–338; three cards are written (309–311), and 312–338 are unused. Every card was typed by this supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. Cards are in `cards/`.*

## Files read in full

All 17, each in full (`cat -n`), before any card was written:

| File | Lines |
| --- | --- |
| `src/substrate/testing_support/__init__.py` | 2 |
| `src/substrate/testing_support/assertions.py` | 102 |
| `src/substrate/testing_support/background_task_start.py` | 10 |
| `src/substrate/testing_support/calculator.py` | 38 |
| `src/substrate/testing_support/claude_harness_lines.py` | 48 |
| `src/substrate/testing_support/claude_token_texts.py` | 6 |
| `src/substrate/testing_support/exception_repr_sites.py` | 16 |
| `src/substrate/testing_support/harness_stream_replay.py` | 18 |
| `src/substrate/testing_support/harness_streams/claude.jsonl` | 5 |
| `src/substrate/testing_support/harness_streams/codex-tools-off.jsonl` | 8 |
| `src/substrate/testing_support/harness_streams/codex.jsonl` | 10 |
| `src/substrate/testing_support/harness_streams/cursor.jsonl` | 17 |
| `src/substrate/testing_support/responders.py` | 72 |
| `src/substrate/testing_support/runtime_faults.py` | 35 |
| `src/substrate/testing_support/time_budget.py` | 21 |
| `src/substrate/testing_support/tool_argument_tables.py` | 28 |
| `src/substrate/testing_support/tool_arguments.py` | 131 |

Read for one fact each, recorded: `src/substrate/runtime/__init__.py` (all 68 lines; the lazy construction card 309 copies); `pyproject.toml` lines 100–270 (ruff `W505` and `line-length = 100`, mypy `files`, the import-linter contracts naming `substrate.testing_support`, hatch `packages = ["src/substrate"]`); `scripts/check_string_loads.sh` (all; `import_module` and `__import__` banned outside `cli/`); `tests/fixtures/tool_schemas_437.json` (existence only).

## Inventory

Every search ran at `fbddbee4`, from the substrate root, with `T=src/substrate/testing_support`.

**S1, `__init__.py` without an import and an `__all__`.**
`for f in $(git ls-files "$T/*__init__.py"); do grep -qE '^(from|import) ' "$f" && grep -q '__all__' "$f" || echo "$f"; done`
Output: `src/substrate/testing_support/__init__.py`. It holds the two licence-header lines only.

**S2, zero-byte files.** `git ls-files $T | while read f; do [ -s "$f" ] || echo "$f"; done`
Output: nothing.

**S3, module docstrings.** For each `git ls-files "$T/*.py"`, `ast.get_docstring` of the module, first line printed. Output: `assertions.py` 'Record-assertion test helpers (F-API-4 / technical §15).'; `calculator.py` "The calculator's two tools, add and mul, that scripted sessions and tests run."; `responders.py` 'respond_to for the PLAIN session-topology test doubles — those the frozen model-call seam'; `tool_arguments.py` 'Doubles for a tool migrated to a typed args Struct (sprints 431-437).'; the other nine print `NONE`.

**S4, history citations.** `grep -nEi 'stage [0-9]|sprint|§|round [0-9]|wave|decision|amendment|r[0-9]+:' $(git ls-files "$T/*.py")`
Output:
```
src/substrate/testing_support/assertions.py:3:"""Record-assertion test helpers (F-API-4 / technical §15).
src/substrate/testing_support/responders.py:9:returns is byte-identical to what `call_responder_metered` produced before stage 6.
src/substrate/testing_support/tool_arguments.py:3:"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).
src/substrate/testing_support/tool_arguments.py:8:stood before sprint 437 removed it. `observe` runs a model's named
```
Paths named in docstrings: only `tests/fixtures/tool_schemas_437.json` (`tool_arguments.py:7`), which exists. `responders.py` names `call_responder_metered`, `call_responder` and "the frozen model-call seam"; `git grep -nE 'call_responder_metered|def call_responder\b' -- src` finds neither, so that docstring describes code that is gone, besides citing "stage 6".

**S5, exception classes.** `grep -nE '^\s*class \w+\((\w*(Error|Exception|Warning))' $(git ls-files "$T/*.py")` prints nothing; `grep -nE '^class '` prints only `calculator.py:17 class Add(Struct, frozen=True)` and `calculator.py:22 class Mul(Struct, frozen=True)`, argument Structs.

**S6, PEP 8 names.** `grep -nE '^\s*(def|class) ' $(git ls-files "$T/*.py") | grep -vE 'def [a-z_][a-z0-9_]*\(|class [A-Z][A-Za-z0-9]*[(:]'` prints nothing. Module-level constants are upper case (`CALCULATOR`, `TOOL_NAME_ADD`, `NO_BUDGET_US`, `FIXTURES`, `REPLAY`, `CODE`, `PROSE`, `SEED`, `THINKING`, `INTERIM`, `FINAL`, `CLAUDE_LINES`); module names are lower case with underscores. The four `.jsonl` names (`codex-tools-off.jsonl` has hyphens) are data files read by path, not modules, so PEP 8's module-name rule does not reach them.

**A4, part code outside its home, read by hand.** No file defines or extends any of the nine parts. `runtime_faults.py` monkeypatches two private `Runtime` methods for tests; `time_budget.py` runs a topology and rewrites `budget_us` in the read envelopes; `calculator.py` defines two Tools, which are not a part. None is a part's code.

### Instances

| Id | Path:line | What is there | Card |
| --- | --- | --- | --- |
| E1 | `__init__.py:1-2` | header-only `__init__.py` of a package with twelve modules | 309 |
| D1 | `assertions.py:3-15` | docstring cites "F-API-4 / technical §15" | 310 |
| D2 | `responders.py:3-24` | docstring cites "stage 6" and describes removed code (`call_responder_metered`, the frozen seam) | 310 |
| D3 | `tool_arguments.py:3-11` | docstring cites "sprints 431-437" and "sprint 437" | 311 |

No instance of zero-byte files, exception classes, part code or PEP 8 naming.

### Order (A5)

The three cards change disjoint files and no import line, so the import graph puts no constraint between them. Deck order is 309, 310, 311. None needs a chunk-1 card beyond what `fbddbee4` holds.

## The cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 309 | `testing-support-init-states-its-parts` | fold (`__init__.py` statement) | `src/substrate/testing_support/__init__.py` | none |
| 310 | `assertions-and-responders-docstrings` | docstring | `src/substrate/testing_support/assertions.py`, `src/substrate/testing_support/responders.py` | none (deck order after 309) |
| 311 | `tool-arguments-docstring` | docstring | `src/substrate/testing_support/tool_arguments.py` | none (deck order after 310) |

Numbers 312–338 are not used.

## Coverage

E1 → 309; D1, D2 → 310; D3 → 311. Each instance has exactly one card; no card covers an instance outside this table.

## Cross-package

No card moves a module, so no importer anywhere needs retargeting, and no card names a substrate-ui file (chunk-1 Settled 12).

For the supervisors of the other second-half packages, two facts:

- **Importers of `testing_support` in another second-half package:** `src/substrate/examples/tool_loop/calculator.py:25` (`from substrate.testing_support.calculator import CALCULATOR`). Unaffected by 309–311. substrate-ui also imports `substrate.testing_support.<module>` (`substrate_boundary.py:52`, `scripts/gen_ci_records.py:22`, `scripts/gen_parked_session_record.py:47` and test files); all keep working.
- **Lines in these files that a move elsewhere would have to retarget:** `assertions.py:25-27` (`..record.framing`, `..record.record_reader`, `..record.projections.divergence`, relative); `time_budget.py:10` (`substrate.record.record_reader`); `calculator.py:11` and `tool_arguments.py:23-30` (`substrate.tools.tool`, `substrate.tools.tool_arguments`); `harness_stream_replay.py:8` (`substrate.models.command_line.responder`); `responders.py:30` (`substrate.models.model_call`). Cards 310 and 311 quote only docstrings and apply before or after such a retarget; their line-count assertions name the import lines they assume.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record.

- **T1. `testing_support/__init__.py` is filled, not removed.** Decision: the package states its parts (309); it does not become a namespace folder as the test folders did (chunk-1 Settled 15). Grounds: project — the plan keeps a package "where a folder holds several modules" and calls a folder with "nothing to state" not a package; this folder holds twelve modules whose names consumers in both repositories import, and `pyproject.toml` names `substrate.testing_support` in two import-linter contracts, which need it to resolve as a package under `substrate`; Settled 15 removed markers only under `tests/` and `research/`, folders with no public surface; SDD — one concept per card; practice — PEP 420 namespace portions are meant for distribution across path entries, not for a folder inside a regular package, and the plan's own sources (httpx `__init__.py`, trio `_core/__init__.py`) state a surface. Revisit if pass 3 or 4 removes most of the modules.
- **T2. The package states names and resolves them lazily.** Decision: the 42 public names of the twelve modules, imported under `TYPE_CHECKING`, listed in `__all__`, and resolved by a module `__getattr__` with `from . import <module>` per branch, as `runtime/__init__.py` does (chunk-1 Settled 7). Grounds: project — `runtime_faults.py:8` imports `pytest`, which only the `dev` extra installs, and substrate-ui's `substrate_boundary.py:52` imports `testing_support.assertions` outside tests, so an eager `__init__` would make every import of the package need pytest; `scripts/check_string_loads.sh` bans `import_module` and `__import__`; listing module names instead of names would make `from . import assertions` inside `__getattr__` recurse through `hasattr`; the form was probed on a toy package (ruff, `mypy --strict`, run-time behaviour); SDD — behavior unchanged; practice — PEP 562 (module `__getattr__`), PEP 484 (`import X as X` re-export). Revisit if the package's modules stop importing optional dependencies.
- **T3. A module with no docstring is not an instance.** Decision: the nine modules without a docstring (`__init__.py` aside, which 309 fills) get no card. Grounds: project — the pass-1 gate reads "Every module docstring opens with one plain sentence", and the concern as given for this chunk is a docstring that cites history or names a missing path; the working agreement says a file "may open with one description"; the chunk-1 gap-B search left files without citations; SDD — no card for a non-instance (B2); practice — PEP 257 asks for a docstring on public modules but the plan's gate is the requirement here (direction 1). Revisit if the Architect reads the plan's "Each file opens with one plain sentence" as requiring one in every file; then nine cards (five pairs) are added in the 312–338 block.
- **T4. New description text.** One sentence each, saying what the file does when pass 1 ends, under 100 columns (`W505`); the old paragraphs go (chunk-1 Settled 9).
- **T5. The `.jsonl` stream names stay.** `codex-tools-off.jsonl` keeps its hyphens: the names are fixture data read by path (`harness_stream_replay.py:10`, the tests that call `replaying(name, ...)`), PEP 8 names Python modules only, and renaming would change test arguments for no pass-1 concern.

## Checklist C on 309–311

- C1–C3: one paragraph, one property; at most two files, one concept each.
- C4: every old line is quoted from the file and was checked by exact match against the tree; every new line is given in full.
- C5–C6: no file is created; every named test file exists and was run at `fbddbee4`: 4, 25 + 11, and 220 passed. `mypy` on the four changed source files passes today.
- C7: each content assertion is a `sed`, `grep`, `test` or `python -c`, under a minute.
- C8: pytest on the covering tests, `ruff check`, `ruff format --check` and `mypy` on the changed files, with `uv run --locked --extra dev --python 3.12`; the full suite, `lint-imports` and conformance run at chunk close.
- C9: no record changes.
- C11: every check passes on exit 0; counts appear only in the observation contracts.
- C12: no test is removed or skipped.

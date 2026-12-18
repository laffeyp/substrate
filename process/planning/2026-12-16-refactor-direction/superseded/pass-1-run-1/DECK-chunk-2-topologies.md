# DECK: pass 1, chunk 2 — `src/substrate/topologies/`

*2026-12-17. Checklist items A, B4 and C for the 15 tracked files under `src/substrate/topologies/`. Written against substrate `fbddbee4` (cards 001–228 built and committed). Card block 399–428; nine cards used, 399–407, in `cards/`. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. No source file was edited and no card was applied to any copy of the tree.*

## Inventory

### Files read in full

All 15 tracked files, each with `cat -n`, at `fbddbee4`:

- `src/substrate/topologies/__init__.py` (2 lines)
- `src/substrate/topologies/best_of_n/__init__.py` (185)
- `src/substrate/topologies/best_of_n/contracts.py` (46)
- `src/substrate/topologies/code_review/__init__.py` (175)
- `src/substrate/topologies/code_review/ci_configuration.py` (27)
- `src/substrate/topologies/code_review/records/ci_mode.record/events-000001.open.jsonl` (30 records)
- `src/substrate/topologies/code_review/records/ci_mode.record/manifest.json` (130 bytes, one line with no trailing newline; `wc -l` prints 0)
- `src/substrate/topologies/coding_flow/__init__.py` (175)
- `src/substrate/topologies/coding_flow/gate.py` (168)
- `src/substrate/topologies/coding_flow/task.py` (166)
- `src/substrate/topologies/tool_loop/__init__.py` (3)
- `src/substrate/topologies/tool_loop/events.py` (55)
- `src/substrate/topologies/tool_loop/model_step.py` (152)
- `src/substrate/topologies/tool_loop/tool_runner.py` (184)
- `src/substrate/topologies/tool_loop/topology.py` (125)

Read for one fact each:
- `src/substrate/producer.py`: lines 8, 20–40, 57–65, 92 (`class Body[In, Out](Protocol)`, in `__all__`).
- `src/substrate/runtime/__init__.py`, in full (the Settled 7 lazy form, compared and not used).
- `src/substrate/__init__.py`: its import lines (the root already loads every core module).
- `src/substrate/models/ollama/responder.py`, `connection.py`: import lines (standard library and `models` only).
- `pyproject.toml`: lines 235–290 (import-linter contracts naming `substrate.topologies`), `[tool.ruff]` (line length 100, `W505` at 100), `packages = ["src/substrate"]`, `[tool.mypy] files`.
- `process/planning/.../pass-1/cards/sprint-040-*.md` (format) and `sprint-067-*.md:101` (it imports `substrate.topologies.tool_loop.tool_runner as t`).

### Searches (run at `fbddbee4`, from the substrate root)

| Id | Concern | Command | Output |
| --- | --- | --- | --- |
| T1 | zero-byte files | `git ls-files src/substrate/topologies \| while read f; do s=$(git cat-file -s HEAD:"$f"); [ "$s" = 0 ] && echo "ZERO $f"; done` | nothing |
| T2 | `__init__.py` without import or `__all__` | `git ls-files 'src/substrate/topologies/*__init__.py' \| while read f; do printf '%s import=%s all=%s\n' "$f" "$(grep -cE '^(from\|import) ' "$f")" "$(grep -c '^__all__' "$f")"; done` | `topologies/__init__.py import=0 all=0`; `best_of_n/__init__.py import=15 all=1`; `code_review/__init__.py import=18 all=0`; `coding_flow/__init__.py import=17 all=1`; `tool_loop/__init__.py import=0 all=0` |
| T3 | module docstrings: citations, length | for each tracked `.py`: `python -c "import ast,re,sys;p=sys.argv[1];d=ast.get_docstring(ast.parse(open(p).read())) or '';m=re.findall(r'stage [0-9]\|sprint [0-9]+\|§[0-9.]*\|round [0-9]\|decision #\|amendment\|r[0-9]+:\|wave-?[0-9]+\|finding #?[0-9]+\|#[0-9]+',d,re.I);print(p,'lines=%d'%len(d.splitlines()),m)"` | `topologies/__init__.py lines=0`; `best_of_n/__init__.py lines=24 ['Wave-0','finding #42','finding 12','#43']`; `best_of_n/contracts.py lines=9 ['#61','#43','#22']`; `code_review/__init__.py lines=17 ['Sprint 130','§8']`; `code_review/ci_configuration.py lines=3`; `coding_flow/__init__.py lines=27`; `coding_flow/gate.py lines=13`; `coding_flow/task.py lines=8`; `tool_loop/__init__.py lines=1`; `events.py`, `model_step.py`, `tool_runner.py` `lines=1`; `tool_loop/topology.py lines=11` |
| T4 | exception classes | `git grep -nE '^class [A-Za-z_]+\(.*(Error\|Exception\|Warning).*\)' -- src/substrate/topologies`; `git grep -nE '\braise\b' -- src/substrate/topologies` | nothing (exit 1); nothing |
| T5 | PEP 8 naming | `uv run --locked --extra dev --python 3.12 ruff check --select N --no-fix src/substrate/topologies` | `All checks passed!` (exit 0) |
| T6 | part code outside its part's home | `git grep -nE '^(class\|def) \|^[A-Za-z_]+ *(:\|=)' -- 'src/substrate/topologies/*.py'`, then each top-level name compared with the parts' modules (`grep -nE '^(class\|type\|[A-Z][A-Za-z]+ =)' src/substrate/producer.py`) | `_Body = Callable[[Any], AsyncIterator[Any]]` at `best_of_n/__init__.py:56`, `code_review/__init__.py:44`, `coding_flow/__init__.py:58`; `ModelStep = Callable[[Any], AsyncIterator[ToolCall \| FinalAnswer]]` at `tool_loop/model_step.py:18`. `producer.py:23` defines the same type as `Body[In, Out]`. |
| T7 | docstrings naming paths that do not exist | read on each docstring; `ls src/substrate/agents` | `tool_loop/__init__.py:3` names `substrate.agents.tool_loop`; `src/substrate/agents` does not exist. `best_of_n/contracts.py` names `process/WORKING_AGREEMENT.md`, which exists. |
| T8 | NOTE comments | `git grep -n '# NOTE' -- src/substrate/topologies` | nothing (exit 1) |
| T9 | importers (for the gate of each change, and the cross-package list) | `git grep -nE 'topologies' -- '*.py' '*.toml' ...` in substrate; `git grep -nE 'substrate\.topologies' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process'` in substrate-ui | 59 lines in substrate (tests, research, scripts, `src/substrate/examples`), 33 in substrate-ui; none is changed by any card (no move) |

### Instances

| Id | Path, line | What is there | Concern |
| --- | --- | --- | --- |
| T-E1 | `topologies/__init__.py:1-2` | licence header only | empty `__init__.py` |
| T-E2 | `tool_loop/__init__.py:1-3` | header and docstring only | empty `__init__.py` |
| T-E3 | `code_review/__init__.py` | 18 imports, no `__all__` | `__init__.py` without `__all__` (plan gate) |
| T-D1 | `best_of_n/__init__.py:3-27` | 25-line docstring; Wave-0, finding #42, KIT_DIARY finding 12, #43 | docstring |
| T-D2 | `best_of_n/contracts.py:3-12` | 10-line docstring; review #61, #43, #22 | docstring |
| T-D3 | `coding_flow/gate.py:3-16` | 14-line docstring, history of the precursor | docstring past one description |
| T-D4 | `coding_flow/task.py:3-11` | 9-line docstring | docstring past one description |
| T-D5 | `coding_flow/__init__.py:3-30` | 28-line docstring with a diagram | docstring past one description |
| T-D6 | `tool_loop/topology.py:3-14` | 12-line docstring | docstring past one description |
| T-D7 | `code_review/__init__.py:3-20` | 18-line docstring; Sprint 130, §8, R-1 | docstring |
| T-D8 | `code_review/ci_configuration.py:3-6` | 4-line docstring | docstring past one description |
| T-D9 | `tool_loop/__init__.py:3` | names `substrate.agents.tool_loop` | docstring naming a path that does not exist |
| T-P1 | `best_of_n/__init__.py:56` | `_Body`, the Producer body restated | part code outside its home |
| T-P2 | `code_review/__init__.py:44` | `_Body` | part code outside its home |
| T-P3 | `coding_flow/__init__.py:58` | `_Body` | part code outside its home |
| T-P4 | `tool_loop/model_step.py:18` | `ModelStep` as a `Callable` | part code outside its home |

Not instances: `events.py`, `model_step.py`, `tool_runner.py` (one-line docstrings, no citation); the two record files (neither zero-byte); the event Structs (`Draft` … `Exhausted`, `CritiquePosted`, `VerdictRendered`, `ToolCall` …, `GateResult`, `CodingTask`), which are each topology's own event kinds, not parts; the `View`, `Join`, `Trigger` and `Producer` instances, which use the parts.

A4, read beyond the searches: `emit_tool_progress` (`tool_runner.py:33-49`) calls `runtime.inject_event`, the external-event path; that is pass 3's concern (plan, "Input as a Producer"), not pass 1's.

A5, order: leaves first by the import graph inside the package. `best_of_n/contracts.py` and `coding_flow/gate.py`, `task.py` import nothing of the package; `best_of_n` imports `contracts`; `coding_flow` imports `best_of_n`, `gate`, `task`; `tool_loop/topology.py` imports `events`, `model_step`, `tool_runner`; the two package markers come last, `topologies/__init__.py` after every subpackage. Docstring cards come first in each file so the later cards quote stable line numbers.

### Probe (K3)

`/private/tmp/claude-501/s/908587274468/scratchpad/probe/p.py`, typed by hand: a copy of the `Body` protocol, a `Callable`-returning wrapper, an `async def` returned as `Body[Any, int]`, a `Body` passed to a `Callable` parameter, and `b or wrapped()` for `Body | None`. `mypy --strict` on it: `Success: no issues found in 1 source file`. It supplied no card text. The docstring lines were measured with `awk '{print length}'` on a scratch file of the typed candidates; two over 100 columns were shortened by hand.

### Baseline

At `fbddbee4`: `pytest -q tests/agents/patterns tests/agents/tool_loop tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py tests/examples/test_examples_are_declarations.py research/tests/swebench/solver/test_swebench_repair.py` — `101 passed in 88.95s`; `mypy src/substrate/topologies src/substrate/examples/tool_loop/calculator.py src/substrate/examples/best_of_n_verified.py` — `Success: no issues found in 15 source files`.

## The cards, in order

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 399 | describe-best-of-n-modules | fold (docstring) | `best_of_n/__init__.py`, `best_of_n/contracts.py` | none |
| 400 | describe-coding-flow-gate-and-task | fold (docstring) | `coding_flow/gate.py`, `coding_flow/task.py` | none |
| 401 | describe-coding-flow-and-tool-loop-topology | fold (docstring) | `coding_flow/__init__.py`, `tool_loop/topology.py` | none |
| 402 | describe-code-review-modules | fold (docstring) | `code_review/__init__.py`, `code_review/ci_configuration.py` | none |
| 403 | producer-body-type-in-best-of-n-and-code-review | fold | `best_of_n/__init__.py`, `code_review/__init__.py` | 399, 402 |
| 404 | producer-body-type-in-coding-flow-and-model-step | fold | `coding_flow/__init__.py`, `tool_loop/model_step.py` | 401 |
| 405 | code-review-package-states-its-parts | add | `code_review/__init__.py` | 402, 403 |
| 406 | tool-loop-package-states-its-parts | add | `tool_loop/__init__.py` | 401, 404 |
| 407 | topologies-package-states-its-parts | add | `topologies/__init__.py` | 405, 406 |

All paths are under `src/substrate/topologies/`. Cards 408–428 are unused.

## Coverage

| Instance | Card |
| --- | --- |
| T-D1, T-D2 | 399 |
| T-D3, T-D4 | 400 |
| T-D5, T-D6 | 401 |
| T-D7, T-D8 | 402 |
| T-P1, T-P2 | 403 |
| T-P3, T-P4 | 404 |
| T-E3 | 405 |
| T-E2, T-D9 | 406 |
| T-E1 | 407 |

Every instance has exactly one card.

## Cross-package

None. No card moves a module or class, so no importer in substrate or substrate-ui is retargeted. The type change of 403 and 404 reaches three callers in `src/substrate/examples` (`best_of_n_verified.py`, `fanout_review.py`, `tool_loop/calculator.py`); those cards run `mypy` on them and change none of them.

## Settled

Grounds per `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record. Settled 1–16 of `DECK-chunk-1.md` bind this deck as written.

- **T-S1. A docstring that runs past one description is an instance, cited or not.** Decision: T-D3 to T-D6 and T-D8 are carded though they cite nothing. Grounds: project — concern 5 of `INVENTORY-chunk-1.md` ("cites … , runs past one description, or is absent"), the plan's gate ("Every module docstring opens with one plain sentence"), Settled 9; SDD — one instance, one card (B2); practice — PEP 257. Revisit never.
- **T-S2. `topologies/__init__.py` is filled, not removed.** Decision: it imports and lists the four topology entry points (407). Grounds: project — the plan, "A folder is a package only if its `__init__.py` imports the package's public parts"; the folder has a public surface, and `pyproject.toml` names `substrate.topologies` as a module in four import-linter contracts; Settled 15 removed markers only where there was nothing to state; SDD — hard rule 6; practice — httpx's `__init__.py` re-exports under one `__all__` (the plan's source). Revisit if a topology leaves the package.
- **T-S3. The package markers import eagerly.** Decision: 406 and 407 use plain relative imports, not Settled 7's module `__getattr__`. Grounds: project — the import-linter contracts forbid every core, adapter and test-support module from importing `substrate.topologies` (T9 shows none does), so there is no cycle; the subpackages import the standard library and substrate modules the root already loads; SDD — the simplest change that meets the gate; practice — PEP 562 exists to break cycles and defer cost, neither present here. Revisit if a core or adapter module comes to import a topology.
- **T-S4. `tool_loop/__init__.py` does not re-export the functions `model_step` and `tool_runner`.** Decision: it states seven names; the two functions stay reachable at their submodule paths. Grounds: project — `sprint-067` and substrate-ui import `substrate.topologies.tool_loop.tool_runner`, and `import a.b.c as x` resolves `c` as an attribute of `a.b`; SDD — behavior unchanged; practice — Python reference, "The import system", 5.4.2 (a loaded submodule is bound as an attribute of its parent, so a function of the same name would shadow it). Revisit if either module is renamed.
- **T-S5. The restated Producer body type uses the Producer's own `Body`.** Decision: `_Body` goes and `ModelStep` keeps its name with the value `Body[Any, ToolCall | FinalAnswer]` (403, 404). Grounds: project — the plan's rule, "A concept in the code that is not one of [the parts] is removed or folded into the part it belongs to", and pass 1's "public names unchanged" (hence `ModelStep` stays); SDD — hard rule 7, one home per name; practice — Fowler, *Inline* / *Remove Middle Man* for a duplicate alias; the probe above for `mypy --strict` compatibility. Revisit in pass 3, if `Body` changes.
- **T-S6. `best_of_n/contracts.py` keeps its name.** Decision: not renamed to `events.py`. Grounds: project — the plan's names table has no row for it, and pass 1 keeps names (`research/` imports `substrate.topologies.best_of_n.contracts` in 3 files); SDD — no instance, no card; practice — PEP 8 sets no rule the name breaks (T5). Revisit in pass 4, with the examples.

## Checklist C on cards 399–407

- C1: each scope is one paragraph, one change, one checkable property.
- C2: every template section is filled; each signal contract reads "None — behavior-preserving" and names `process/signals/current.json`.
- C3: two files at most per card (399–404 two, 405–407 one), one concept each.
- C4: each card gives the old lines by number and text and the new lines in full; line numbers after an earlier card in the same file are given as that card leaves the file (`best_of_n/__init__.py` −24 after 399; `code_review/__init__.py` −17 after 402 and −2 after 403; `coding_flow/__init__.py` −27 after 401).
- C5: no card creates a path.
- C6: every named test exists at `fbddbee4` (`ls tests/agents/patterns tests/agents/tool_loop`); every named source file exists.
- C7: every assertion is a `grep`, `sed` or `python -c` that exits non-zero on failure.
- C8: each card runs the tests covering its files, `ruff check`, `ruff format --check` and `mypy` on its changed files with `uv run --locked --extra dev --python 3.12`; 403 and 404 add `mypy` on the `src` callers of the changed types.
- C9: no record changes by design.
- C10: each card's self-review checklist is ticked.
- C11: every check passes on exit 0; none records a count.
- C12: no test is removed or skipped.

## Not done

Nothing in this chunk. The pass-1 hook and CI check for `__init__.py` files (Settled 14) is not cut here; it belongs to the close of the pass, after every second-half chunk.

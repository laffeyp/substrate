# DECK: pass 1, chunk 2, examples (b) — cards 269–278

*2026-12-17. Checklist items A, B4 and C for the 35 tracked files under `src/substrate/examples/` outside `manifests/`, `conversation/`, `spec_references/`, `tool_loop/` and `templates/`. Written against substrate `fbddbee4`. Every card was typed by the card-writing supervisor; no program wrote any card text, and no other agent was started. No source file was edited and nothing was committed. Block 269–308 was assigned; ten cards are used, 279–308 are free.*

## Inventory

### The files (35), and how each was read

`git ls-files src/substrate/examples | grep -vE 'examples/(manifests|conversation|spec_references|tool_loop|templates)/'`

Read in full (`cat -n`):

| File | Lines |
|---|---|
| `README.md` | 72 |
| `__init__.py` | 28 |
| `adversarial_pair.py` | 169 |
| `best_of_n_verified.py` | 137 |
| `ci_configurations.py` | 78 |
| `code_evolution.py` | 323 |
| `debate.py` | 45 |
| `fanout_review.py` | 104 |
| `game_of_life.py` | 203 |
| `intel_asymmetry.py` | 95 |
| `natural_conversation.py` | 100 |
| `pair_coding.py` | 181 |
| `prisoners_dilemma.py` | 70 |
| `recursive_decomposition.py` | 172 |
| `research_sweep.py` | 227 |
| the 10 `*/records/ci_mode.record/manifest.json` files (one line each) | 1 |

Read at one fact (K4): the ten `*/records/ci_mode.record/events-000001.open.jsonl` files tracked here (`adversarial_pair` 39 lines, `debate` 27, `game_of_life` 264, `game_of_life_glider` 1,002, `intel_asymmetry` 33, `natural_conversation` 147, `natural_conversation_bare` 35, `pair_coding` 33, `prisoners_dilemma` 13, `recursive_decomposition` 34; 532 KB together). Each was read at its first line, the `RunStarted` event, for one fact: a Producer's `fingerprint` holds `author_version` and `qualname` only, so a docstring edit changes no record. They are machine-written run records; no card changes them, and the concern searches below ran over them.

Read for facts cited by card 278: `src/substrate/runtime/__init__.py` (68 lines, in full), `pyproject.toml` lines 125–142 (ruff) and 220–295 (import-linter contracts), `tests/examples/test_golden_master.py` lines 1–30, `tests/agents/tool_loop/test_tool_loop_declared.py` lines 1–25, `tests/test_installed_public_examples.py` lines 1–80 and its markers, `../substrate-ui/launch/catalog.py` lines 130–150.

### Searches (run at `fbddbee4`) and their output

1. **Zero-byte files.** `git ls-files -z src/substrate/examples | xargs -0 find -empty -type f | grep -vE 'examples/(manifests|conversation|spec_references|tool_loop|templates)/'` printed nothing. No instance.
2. **Empty `__init__.py`** (no import, no `__all__`). `grep -cE '^(from|import) |__all__' src/substrate/examples/__init__.py` printed `0`. One instance: `__init__.py` lines 1–28 are the license header, two blank lines and NOTE comment 18; no docstring.
3. **Module docstrings citing sprint, stage, round, wave, §, decision, amendment or a design review.** For each `.py` file, `ast.get_docstring` matched against `(?i)stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|\bwave[ -][0-9]+|design review r[0-9]`:
   - `adversarial_pair.py`: `Wave 13`, `Stage 5`, `design review r3`
   - `code_evolution.py`: `stage 5`
   - `game_of_life.py`: `Wave 15`, `Stage 5`, `design review r3`
   - `pair_coding.py`: `Sprint 131`, `Stage 5`, `design review r3`
   - `recursive_decomposition.py`: `Sprint 132`, `Decision #17`
   - the other nine: none
4. **Module docstrings naming paths that do not exist.** Each path in backticks in each docstring tested with `[ -e ]` from the module's folder or the repository root, as the text reads:
   - `../conversation.py` (in `debate.py`, `intel_asymmetry.py`, `prisoners_dilemma.py`): missing; the engine is `conversation/engine.py`.
   - `examples/ci_configurations.py:debate` (in `ci_configurations.py`): `examples/` does not exist at the repository root.
   - `tests/test_code_evolution_declared_383.py` (in `code_evolution.py`): missing; the test is `tests/examples/test_code_evolution_declared.py`.
   - Present: `conversation/engine.py`, `natural_conversation_bare/records/`, `scripts/gen_topology_records.py`, each example's own `<name>/records/`.
5. **Exception classes outside an exceptions module.** `grep -nE '^class \w+\((\w*(Error|Exception)\w*)'` over the 14 `.py` files: exit 1, no match. Read in full: every class is a `msgspec.Struct` event or a `StrEnum`. No instance.
6. **Part code outside its part's home.** By reading: the files define event Structs, `_Vocab` enums, Producer bodies and topology functions, and use the parts through their public names. None defines a Producer, View, Trigger, Route, Predicate, TerminationPolicy, Bus, Event or record type. No instance. (The `Fragment` and `as_fragment` uses in `natural_conversation.py:21,57` and `fanout_review.py:96` are pass 3 and pass 6.)
7. **Naming against PEP 8.** `grep -nE '^\s*(def|class) [a-z]+[A-Z]|^\s*def [A-Z]|^class [a-z]'` and `grep -nE '^\s*[a-z]+[A-Z]\w* *[:=]'` over the 14 files: exit 1 both, no match. No exception class to check for the `Error` suffix. Read in full: constants are upper case, classes CapWords, functions and variables snake_case. No instance.

### Found by reading (A4)

- `README.md` names paths that do not exist (`src/substrate/agents/patterns/code_review/`, `agents/patterns/coding_flow/`, `examples/ci_configurations.py:<name>`, `examples/debate/records/...`, `python3 -m examples.conversation.score`) and "Wave-11". It is not a module docstring, so none of the pass-1 concerns covers it; see Settled 3.

### Order (A5)

The ten instances are in ten files. Nine are docstrings with no dependency between them. `__init__.py` names the twelve example modules, so it comes after them: modules before the package that states them. Derived from the import lines read in each file: `ci_configurations.py` imports eight example modules; no example module imports `ci_configurations` or the package `__init__`.

## The cards

| Card | Slug | Kind | Files | Prerequisites |
|---|---|---|---|---|
| 269 | adversarial-pair-docstring | docstring | `src/substrate/examples/adversarial_pair.py` | none |
| 270 | ci-configurations-docstring | docstring | `src/substrate/examples/ci_configurations.py` | none |
| 271 | code-evolution-docstring | docstring | `src/substrate/examples/code_evolution.py` | none |
| 272 | debate-docstring | docstring | `src/substrate/examples/debate.py` | none |
| 273 | game-of-life-docstring | docstring | `src/substrate/examples/game_of_life.py` | none |
| 274 | intel-asymmetry-docstring | docstring | `src/substrate/examples/intel_asymmetry.py` | none |
| 275 | pair-coding-docstring | docstring | `src/substrate/examples/pair_coding.py` | none |
| 276 | prisoners-dilemma-docstring | docstring | `src/substrate/examples/prisoners_dilemma.py` | none |
| 277 | recursive-decomposition-docstring | docstring | `src/substrate/examples/recursive_decomposition.py` | none |
| 278 | state-examples-package | fold (package statement) | `src/substrate/examples/__init__.py` | 269–277 (deck order only) |

Every card's commands were run on the tree at `fbddbee4` before the card was written: `ruff check`, `ruff format --check` and `mypy` on the 14 files exit 0, and the 18 test modules the cards name pass together (104 passed). Each card's checks are its own file's `ruff check`, `ruff format --check`, `mypy` (all files are under `src/substrate`), and the tests that import that module, found with `git grep -lF 'examples.<module>' -- '*.py'`. `tests/examples/test_real_model_demos.py` imports five of the modules and runs against a live Ollama model when one is present; it is left to chunk close. No card runs conformance, `lint-imports` or the record comparison (direction 25).

## Coverage

| Instance | Card |
|---|---|
| `__init__.py`: no import, no `__all__`, no docstring | 278 |
| `adversarial_pair.py` docstring: Wave 13, Stage 5, design review r3 | 269 |
| `ci_configurations.py` docstring: `examples/ci_configurations.py:debate` | 270 |
| `code_evolution.py` docstring: stage 5; `tests/test_code_evolution_declared_383.py` | 271 |
| `debate.py` docstring: `../conversation.py` | 272 |
| `game_of_life.py` docstring: Wave 15, Stage 5, design review r3 | 273 |
| `intel_asymmetry.py` docstring: `../conversation.py` | 274 |
| `pair_coding.py` docstring: Sprint 131, the sprint card, Stage 5, design review r3 | 275 |
| `prisoners_dilemma.py` docstring: `../conversation.py` | 276 |
| `recursive_decomposition.py` docstring: Sprint 132, Decision #17 | 277 |

No instance has two cards. Each docstring card replaces the whole docstring, so a file with several citations has one card.

## Cross-package

No card moves a module, so no importer is retargeted. No card names a file in another second-half package. For the other writers' information:

- Card 278 makes `substrate.examples` state twelve names. The other examples writer (`conversation/`, `spec_references/`, `tool_loop/`) cards those subpackages; card 278 does not name them and does not depend on their state.
- `tests/test_installed_public_examples.py` (run by card 278) asserts each `manifests/*.bundle/per-turn.md` exists (`is_file`); the card that fills or removes those zero-byte files belongs to the other examples writer and changes that test.
- The example modules import from `substrate.models` (`model_call`, `deterministic_responder`, `ollama.responder`), `substrate.topologies` (`best_of_n`, `code_review`, `coding_flow.gate`, `coding_flow.task`) and `substrate.examples.conversation`. If a writer for `models`, `topologies` or examples (a) moves any of those modules, the importers here are: `adversarial_pair.py:36,114,115`; `best_of_n_verified.py:12,13`; `ci_configurations.py:26`; `code_evolution.py:60–62,68–73`; `fanout_review.py:15,16`; `natural_conversation.py:19,20,22–35`; `pair_coding.py:50`; `recursive_decomposition.py:33`; `research_sweep.py:31`; `debate.py:15`; `intel_asymmetry.py:21`; `prisoners_dilemma.py:21`. Their retarget cards run after cards 269–277, which change lines 3 to 46 only and shift each later line up by the docstring's lost lines (21, 7, 43, 7, 33, 9, 33, 9, 18 for 269–277 in order).

## Settled

On the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record.

1. **The examples package states its parts lazily.** Decision: `examples/__init__.py` imports the twelve `*_topology` functions under `TYPE_CHECKING`, lists them in `__all__`, and resolves each on first use through a module `__getattr__` (278). Grounds: project — direction 6 and the plan ("a folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`"); the folder holds 14 modules, so it stays a package; `fanout_review.py` and `code_evolution.py` import `topologies.code_review`, `topologies.coding_flow` and the Ollama adapter, so eager imports would make every `import substrate.examples.<one>` import them, a behavior change; DECK-chunk-1 Settled 7 already uses this form for `runtime/`; SDD — behavior unchanged, one file; practice — PEP 562 (module `__getattr__`), PEP 484 on `import X as X` re-exports. Revisit in pass 4, which makes each example its own runnable module or folder.
2. **What the package names.** Decision: the twelve example topology functions, not `ci_configurations` nor the subpackages. Grounds: project — each example module's entry is its `*_topology` function (12 module-level `def`s, `git grep -n '^def .*_topology('`); `ci_configurations` is support that tests and scripts import by its own path; the subpackages are the other writer's; SDD — one concept; practice — httpx and trio state their surface in `__init__.py` (plan, "The established way"). Revisit in pass 4.
3. **`README.md` is not carded in pass 1.** Decision: its stale paths and "Wave-11" stay until pass 4, which rewrites the examples and their layout. Grounds: project — the pass-1 concerns are empty files, module docstrings, exceptions, part placement and names; a README is none of them, and pass 1 moves no example, so no path in it changes in this pass; direction 1 makes the NOTE in `__init__.py` (pass 4) the requirement for the examples' layout; SDD — a card covers one concern of its pass; practice — PEP 257 governs docstrings, not package READMEs. Revisit in pass 4.
4. **Docstring wording.** As DECK-chunk-1 Settled 9: one sentence saying what the file does when pass 1 ends; the old paragraphs go, among them the "Determinism note" of `pair_coding.py` (a sprint card's history; its reason belongs in a commit message). Each new line fits `max-doc-length = 100`.
5. **The run records.** Decision: no card changes or regenerates them. Grounds: a Producer's fingerprint is `qualname` and `author_version` (first event of each record), so a docstring edit leaves each record byte-identical; the comparison runs at chunk close (direction 25).

## Not done

- The ten `events-000001.open.jsonl` records (532 KB) were not read line by line; each was read at its first event for the fingerprint fact and searched by the commands above. No card changes them.
- Cards 279–308 are unused.

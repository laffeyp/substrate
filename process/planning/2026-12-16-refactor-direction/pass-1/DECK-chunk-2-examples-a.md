# DECK: pass 1, chunk 2, examples part a — manifests, conversation, spec_references, tool_loop, templates

*2026-12-17. Checklist items A1–A5, B and C for 34 files of the second half. Written against substrate `fbddbee4` and substrate-ui `ca6087b5`. Cards 229–241 are in `cards/`; the block 229–268 has 27 numbers unused. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. No source file was edited, no card was applied to any tree, nothing was committed, and `process/BLACKBOARD.md` was not written.*

## The files

The 34 tracked files of `git ls-files src/substrate/examples/manifests src/substrate/examples/conversation src/substrate/examples/spec_references src/substrate/examples/tool_loop src/substrate/examples/templates`, each read in full (`cat -n`, every line):

- `conversation/`: `__init__.py`, `engine.py`, `score.py`, `instruments/__init__.py`, `instruments/common_ground.py`, `instruments/grader.py`, `instruments/repair.py`, `instruments/scoring.py`
- `spec_references/`: `__init__.py`, `codesynth.py`, `ensemble.py`, `pipeline.py`, `walkthrough.py`
- `tool_loop/`: `calculator.py`, `records/ci_mode.record/events-000001.open.jsonl`, `records/ci_mode.record/manifest.json`
- `manifests/`: `best_of_n_verified.manifest.toml`, `code_review.manifest.toml`, `research_sweep.manifest.toml`, and for each of the three `.bundle/` folders `bundle.toml`, `methodology.md`, `per-turn.md`, `style.md`
- `templates/`: `best_of_n_verified.tmpl.md`, `code_review.tmpl.md`, `research_sweep.tmpl.md`

Files outside the set, read because a card changes them or cites them:

- `tests/test_installed_public_examples.py`, read in full (205 lines); card 229 changes it.
- `tests/examples/conversation/test_instruments_scoring.py`, read in full (65 lines); card 235 changes it.
- `src/substrate/examples/natural_conversation.py:20-36`, read at the import block (the names card 236 and 237 state).
- `src/substrate/examples/best_of_n_verified.py:116`, `fanout_review.py:91`, `research_sweep.py:155`, read at the line each manifest cites (231–233).
- substrate-ui `topologies/session/prompt_assembly/guidance_bundles/bundles.py:100-135,255-300` (how a slot file loads; 229, 230) and `command_line/bundle.py:30-60,120-140` (what `per-turn.md` the CLI writes; 230).
- `scripts/strip_comments.py:10,30-33,186-191` (which suffixes the comment check covers; Settled 3).
- `pyproject.toml`, `[tool.ruff]` and `[tool.ruff.lint]` (line length 100, `W505`).
- `process/WORKING_AGREEMENT.md:9-11` (the comment rule).

Governing documents read in full first: `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`, `pass-1/CHUNKS.md`, and `DECK-chunk-1.md` lines 1–54 and its "Settled" section (lines 431–450). Cards 132 and 228 were read as the format.

## Inventory

### The concerns (plan, pass 1)

- **No empty files.** "No file in either codebase is empty. An `__init__.py` that holds only a license header or a docstring holds nothing, so it counts as empty. A folder is a package only if its `__init__.py` imports the package's public parts and lists them in `__all__`."
- **Zero-byte files.** "Each gets the content it stands for or goes." "`tests/test_installed_public_examples.py` requires every bundle's `per-turn.md` to exist, and changes with the card that removes them."
- **Docstrings.** Module docstrings citing stages, sprints, rounds, section marks, decisions or amendments; "Each file opens with one plain sentence saying what it does." The brief adds docstrings naming paths that do not exist.
- **Exceptions.** "One exceptions module per package"; PEP 8, the `Error` suffix.
- **Part code outside its part's home**, and **naming against PEP 8**.

### Searches

Every search ran at `fbddbee4` from `substrate/`, under `bash -c` with `F="src/substrate/examples/manifests src/substrate/examples/conversation src/substrate/examples/spec_references src/substrate/examples/tool_loop src/substrate/examples/templates"`. A first run of the same commands under zsh left `$F` unsplit, so the loops read no file and `ruff` read the whole tree; that run is discarded, and the outputs below are from the `bash` run.

**S0, the set.** `git ls-files $F | wc -l` → `34`.

**S1, zero-byte files.** `for f in $(git ls-files $F); do test -s "$f" || echo "$f"; done`

```
src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md
src/substrate/examples/manifests/research_sweep.bundle/per-turn.md
```

**S2, `__init__.py` without an import and an `__all__`.** `for f in $(git ls-files $F | grep "__init__.py$"); do grep -qE "^(from|import) " "$f" && grep -q "__all__" "$f" || echo "$f"; done`

```
src/substrate/examples/conversation/__init__.py
src/substrate/examples/conversation/instruments/__init__.py
src/substrate/examples/spec_references/__init__.py
```

**S3, module docstrings that cite.** For each `.py` file, `ast.get_docstring` matched case-insensitively against `stage [0-9]|sprint [0-9]|§|round [0-9]|wave [0-9]|decision #|amendment|r[0-9]+:|r-[0-9]|review r[0-9]`:

```
src/substrate/examples/conversation/engine.py ['Wave 1', 'Stage 5', 'review r3']
src/substrate/examples/conversation/instruments/__init__.py ['Wave 1']
src/substrate/examples/spec_references/codesynth.py ['R-3', '§', 'R-3', 'stage 5']
src/substrate/examples/spec_references/ensemble.py ['R-1', '§', 'R-1', 'stage 5']
src/substrate/examples/spec_references/pipeline.py ['R-2', '§', '§', 'stage 5']
src/substrate/examples/spec_references/walkthrough.py ['§', 'R-1', 'R-2', 'R-3', 'R-2', 'R-1', 'R-3']
```

`R-1`, `R-2`, `R-3` are the reference topologies' names in the product spec, not rounds; the new sentences avoid them so the same search prints nothing after the cards.

**S4, exception classes.** `git grep -nE "^class [A-Za-z_]+\(.*(Error|Exception)\)" -- $F` (a first form with `\w`, which `git grep -E` does not support, printed nothing and is discarded):

```
src/substrate/examples/conversation/instruments/scoring.py:26:class ScoringError(Exception):
```

**S5, citations and stale line numbers in every file, comments included.** `git grep -nE "§|[Ss]print|[Ss]tage [0-9]|[Ww]ave [0-9]|\.py:[0-9]+|[Pp]iece [A-Z]" -- $F`

```
src/substrate/examples/conversation/engine.py:3:  (Wave 13)
src/substrate/examples/conversation/engine.py:21: Stage 5 of the substrate refactor
src/substrate/examples/conversation/instruments/__init__.py:3: (Wave 13, …
src/substrate/examples/manifests/best_of_n_verified.manifest.toml:2: (best_of_n_verified.py:116)
src/substrate/examples/manifests/best_of_n_verified.manifest.toml:4: per §7.2
src/substrate/examples/manifests/best_of_n_verified.manifest.toml:14: per §7.6 line 1038
src/substrate/examples/manifests/code_review.manifest.toml:2: (fanout_review.py:91)
src/substrate/examples/manifests/code_review.manifest.toml:4: (per §7.1)
src/substrate/examples/manifests/code_review.manifest.toml:11: TECH-SPEC §7.6 line 1038
src/substrate/examples/manifests/code_review.manifest.toml:30: Piece H (sprint 230) … sprint 231
src/substrate/examples/manifests/research_sweep.manifest.toml:2: (research_sweep.py:155)
src/substrate/examples/manifests/research_sweep.manifest.toml:5: (§7.4 …)
src/substrate/examples/spec_references/codesynth.py:3: (product §8)
src/substrate/examples/spec_references/codesynth.py:23: stage 5 of the substrate refactor
src/substrate/examples/spec_references/ensemble.py:3: (product §8)
src/substrate/examples/spec_references/ensemble.py:17: stage 5 of the substrate refactor
src/substrate/examples/spec_references/pipeline.py:3: (product §8; §0.1)
src/substrate/examples/spec_references/pipeline.py:25: stage 5 of the substrate refactor
src/substrate/examples/spec_references/walkthrough.py:3: (product §8)
```

(Each line shortened to the matched words; the full lines are quoted in the cards.)

**S6, paths named in the files.** Read by hand from every file; each checked:
- `engine.py:28` names `web/app/derive/structure.ts`: `ls ../substrate-ui/web/app/derive/structure.ts` fails, and `ls -d web` in substrate fails.
- `score.py:3` names `python -m examples.conversation.score`; `walkthrough.py:5` names `python -m examples.spec_references.walkthrough`. No module `examples` exists; the modules run as `substrate.examples.…` (`tests/examples/conversation/test_score_command.py:56`).
- `walkthrough.py:18` names `docs/walkthroughs/`: exists (`README.md`, `records`).
- The three manifests' header line numbers: `sed -n 116p src/substrate/examples/best_of_n_verified.py` prints a `raise ValueError(...)`; `sed -n 91p src/substrate/examples/fanout_review.py` prints `linger_seconds=linger_seconds,`; `sed -n 155p src/substrate/examples/research_sweep.py` prints `def synthesis_failed(...)`. None is the function the comment names.

**S7, PEP 8 names.** `uv run --locked --extra dev --python 3.12 ruff check --select N --no-cache $(git ls-files $F | grep "\.py$")` → `All checks passed!`, exit 0. By hand: every class is CapWords, every exception ends in `Error`, every constant is upper case.

**S8, folders.** `for d in $(git ls-files $F | xargs -n1 dirname | sort -u); do echo "$d: $(ls $d)"; done`: `conversation/` holds `__init__.py`, `engine.py`, `score.py`, `instruments/`; `conversation/instruments/` holds `__init__.py` and four modules; `spec_references/` holds `__init__.py` and four modules; `tool_loop/` holds `calculator.py` and `records/`, and no `__init__.py`; `manifests/` and `templates/` hold data files.

**S9, part code outside its home.** `git grep -nE "^class " -- $F`, and the whole of each file read: the classes are event Structs (`Turn`, `CodeChunk`, `Row`, …), closed-name enums (`_Vocab`, `_OuterKind`), a consumer View state (`pipeline.py:103` `_InvalidByRow`), a firing key (`codesynth.py:114` `_DeclCountKey`), scoring dataclasses and `ScoringError`. Each is an example's own use of the parts; none is library code for a part. No instance.

**S10, importers of what the cards change.** `git grep -n ScoringError` (substrate) and the same in substrate-ui; `git grep -nE "from substrate\.examples\.(conversation|spec_references)[a-z_.]* import"`; `git grep -nE "(best_of_n_verified|research_sweep)\.bundle" -- ':!process'` (prints nothing); `git grep -n "per-turn"` in both repositories. Results are cited in cards 229–238.

**Comments.** `git grep -n NOTE -- $F` prints nothing: none of the 34 files holds a NOTE comment. The `.py` files hold no comment besides the licence header and two `# noqa: BLE001` tool instructions (`score.py:35,40`), which stay (`process/WORKING_AGREEMENT.md:11`).

### Instances

| Id | Path:line | What is there |
| --- | --- | --- |
| Z1 | `manifests/best_of_n_verified.bundle/per-turn.md` | zero bytes |
| Z2 | `manifests/research_sweep.bundle/per-turn.md` | zero bytes |
| Z3 | `tests/test_installed_public_examples.py:78` | requires every bundle's `per-turn.md` (the plan ties it to Z1, Z2) |
| E1 | `conversation/__init__.py:3-5` | docstring only |
| E2 | `conversation/instruments/__init__.py:3-13` | docstring only, citing "Wave 13" |
| E3 | `spec_references/__init__.py:1-2` | licence header only |
| X1 | `conversation/instruments/scoring.py:26-27` | `class ScoringError(Exception)` outside an exceptions module |
| X2 | `tests/examples/conversation/test_instruments_scoring.py:13` | the one importer of `ScoringError` |
| D1 | `conversation/engine.py:3-31` | docstring citing Wave 13, Stage 5, design review r3; names `web/app/derive/structure.ts` |
| D2 | `conversation/score.py:3` | docstring naming `examples.conversation.score` |
| D3 | `spec_references/codesynth.py:3-29` | docstring citing product §8, stage 5 |
| D4 | `spec_references/ensemble.py:3-26` | docstring citing product §8, stage 5 |
| D5 | `spec_references/pipeline.py:3-37` | docstring citing product §8, §0.1, stage 5 |
| D6 | `spec_references/walkthrough.py:3-19` | docstring citing product §8; names `examples.spec_references.walkthrough` |
| M1 | `manifests/best_of_n_verified.manifest.toml:1-4,14-17` | header cites `best_of_n_verified.py:116` (stale) and §7.2; second comment cites §7.6 |
| M2 | `manifests/code_review.manifest.toml:1-4,11-15,30-31` | header cites `fanout_review.py:91` (stale) and §7.1; others cite §7.6, "Piece H (sprint 230)", "sprint 231" |
| M3 | `manifests/research_sweep.manifest.toml:1-5,13-16` | header cites `research_sweep.py:155` (stale) and §7.4; a second comment |

Found by reading, beyond the searches: D2 and D6's wrong module paths and D1's missing path (S6); the stale line numbers of M1–M3 (S6); Z3 (the plan names it).

### Order (A5)

Worked out from the imports read in each file. Leaves first: the data files (Z, M) import nothing; `instruments/exceptions.py` (new) imports nothing, `scoring.py` imports it, `grader.py` imports `scoring`, the `instruments` package states all four, `engine.py` imports `instruments.repair`, the `conversation` package states `engine`. `spec_references`' three topology modules import nothing of the package; `walkthrough.py` imports all three. A package's `__init__.py` is filled after its sub-package's. Docstring cards change no import and can run anywhere after; they come last.

## The cards, in order

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 229 | installed-examples-test-checks-only-the-shipped-per-turn-line | change (test) | `tests/test_installed_public_examples.py` | none |
| 230 | remove-the-two-empty-per-turn-files | remove | `manifests/best_of_n_verified.bundle/per-turn.md`, `manifests/research_sweep.bundle/per-turn.md` | 229 |
| 231 | best-of-n-verified-manifest-one-description | docstring | `manifests/best_of_n_verified.manifest.toml` | none |
| 232 | code-review-manifest-one-description | docstring | `manifests/code_review.manifest.toml` | none |
| 233 | research-sweep-manifest-one-description | docstring | `manifests/research_sweep.manifest.toml` | none |
| 234 | move-scoring-error-to-instruments-exceptions | move | `conversation/instruments/exceptions.py` (new), `conversation/instruments/scoring.py` | none |
| 235 | retarget-scoring-error-importer-and-close-old-place | retarget | `tests/examples/conversation/test_instruments_scoring.py`, `conversation/instruments/scoring.py` | 234 |
| 236 | conversation-instruments-init-states-its-parts | change (`__init__`) | `conversation/instruments/__init__.py` | 235 |
| 237 | conversation-init-states-its-parts | change (`__init__`) | `conversation/__init__.py` | 236 |
| 238 | spec-references-init-states-its-parts | change (`__init__`) | `spec_references/__init__.py` | none |
| 239 | conversation-engine-and-score-docstrings | docstring | `conversation/engine.py`, `conversation/score.py` | none |
| 240 | codesynth-and-ensemble-reference-docstrings | docstring | `spec_references/codesynth.py`, `spec_references/ensemble.py` | none |
| 241 | pipeline-and-walkthrough-reference-docstrings | docstring | `spec_references/pipeline.py`, `spec_references/walkthrough.py` | none |

Paths under `src/substrate/examples/` are shortened. Cards run in number order. Numbers 242–268 are not used.

## Coverage

| Instance | Card |
| --- | --- |
| Z3 | 229 |
| Z1, Z2 | 230 |
| M1 | 231 |
| M2 | 232 |
| M3 | 233 |
| X1 | 234 |
| X2 | 235 |
| E2 | 236 |
| E1 | 237 |
| E3 | 238 |
| D1, D2 | 239 |
| D3, D4 | 240 |
| D5, D6 | 241 |

Each instance has one card; no card covers an instance another covers. After 241, S1–S5 print nothing over the 34 files (S3's pattern included `r-[0-9]`, which the new sentences avoid), and S2's loop prints nothing.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `DECK-chunk-1.md` Settled 4, 5, 6, 9 and 13 bind these cards and are cited in them as "deck-chunk-1 Settled N".

1. **The two empty `per-turn.md` files go; they are not filled.** Decision: remove them (230), after the installed-examples test stops requiring them (229). Grounds: project — the plan, "each gets the content it stands for or goes"; neither bundle has a per-turn line, and the loader reads an absent slot as `""`, the value the empty file gave (substrate-ui `bundles.py:104-129`); inventing a line would change the prompt a session assembles; SDD — behavior unchanged, two files a card (the test is a third file, hence 229 first, with a check that holds before and after); practice — an optional file read with a default is the loader's own contract (`_read_prose_slot` returns `""` when neither `per_turn.md`, `per-turn.md` nor a folder exists), so the absent file is the declared form of "no per-turn line". Revisit if a bundle schema ever makes `per-turn.md` required.
2. **What an examples package's `__init__.py` states.** Decision: the names that modules outside the package import from its submodules (`git grep` recorded in each card), and not the module run by `python -m` (`score.py`, `walkthrough.py`). Grounds: project — the plan, "imports the package's public parts and lists them in `__all__`"; deck-chunk-1 filled the source `__init__.py` files it kept (Settled 7) and removed header-only ones only under `tests/` and `research/` (Settled 15), and these folders hold four or five modules each, so the plan keeps them as packages; SDD — one concept a card, leaves first; practice — httpx's `__init__.py` re-exports its public names under one `__all__` (the plan's source), PEP 8 on `__all__` for a module's public names, and CPython `Lib/runpy.py`, which warns when a `-m` target is already in `sys.modules` after its package's import. Every importer keeps its submodule path; the package names are added, not moved to. Revisit in pass 4, which gives each example its own module or folder.
3. **A TOML manifest's header comment is its description, and its other comments go.** Decision: each manifest keeps one first-line comment saying what it is; the other comments are removed in the same card (231–233). Grounds: project — `process/WORKING_AGREEMENT.md:11`, "A file may open with one description of what it is. There is no other comment in it"; the comments cite spec sections and sprints, and the plan's docstring concern is that pattern (direction 4, the comments name patterns); `scripts/strip_comments.py` checks only `.py` and script suffixes (lines 30, 186), so no tool does this for `.toml`; SDD — one file, one concept a card; practice — PEP 257's one-line summary, applied to the file's only comment. `tomllib` drops comments, so the data is unchanged, which each card checks with a `diff` of the parsed TOML. Revisit never.
4. **`ScoringError` goes to `conversation/instruments/exceptions.py`.** Decision: the instruments package gets its own exceptions module (234), the one importer moves to it, and `scoring.py`'s re-export closes in the same card (235). Grounds: project — the plan's row "One exceptions module per package" and deck-chunk-1 Settled 4; `ScoringError` is raised only in `scoring.py` and imported only by one test (`git grep -n ScoringError`, both repositories); SDD — move, then retarget, two files each; practice — requests `exceptions.py`, httpx `_exceptions.py`; the old place re-exports with `import X as X` until its importer moves (deck-chunk-1 Settled 6, PEP 484). Revisit in pass 4, if the conversation examples are regrouped.
5. **`tool_loop/` is left as it is.** Decision: no card. Grounds: project — it has no `__init__.py`, so it holds no empty file and states no package; it is the folder of one example and its committed record, the layout the other examples have (`debate.py` beside `debate/records/`), and its module path `substrate.examples.tool_loop.calculator` is imported by `tests/support/tool_loop.py:11` and probed by `tests/test_installed_public_examples.py:62`; pass 4 gives every example "one module or folder per example"; SDD — no change without an instance; practice — PEP 420 namespace folders. Revisit in pass 4.
6. **Docstrings that cite nothing are not carded.** Decision: `common_ground.py`, `grader.py`, `repair.py`, `scoring.py` and `calculator.py` keep their docstrings. Grounds: project — S3 and S5 find no citation or path in them, and each opens with a one-line summary, the plan's gate; SDD — a card per instance, none here; practice — PEP 257. Revisit if the pass gate is read as one sentence and nothing else.
7. **The run record, the templates and the bundle prose are left alone.** Decision: no card. Grounds: project — the record is generated (`process/WORKING_AGREEMENT.md:11`, "Generated files are left as their generator writes them"), and the templates and bundle `.md` files are prompt text with no comment and no citation (S5); SDD — no instance; practice — n/a. Revisit never.

## Cross-package

No card here moves a module that an importer outside these 34 files uses: 234 moves `ScoringError`, whose one importer is a test (235), and 236–238 add package names without moving any. So no other writer's file must change for these cards.

The other direction, for the writers of the other second-half packages: these files import their packages, and a move there must retarget these lines.

- **models** (the plan renames `models/`): `conversation/engine.py:47-49` (`substrate.models.deterministic_responder`, `.ollama.responder`, `.model_call`), `conversation/instruments/common_ground.py:22`, `grader.py:23`, `repair.py:20` (`substrate.models.model_call`), `spec_references/ensemble.py:37`, `pipeline.py:51`, `walkthrough.py:35-36`, `tool_loop/calculator.py:14-15`.
- **record**: `spec_references/walkthrough.py:33` (`substrate.record.record_reader`).
- **topologies**: `tool_loop/calculator.py:16-24` (`substrate.topologies.tool_loop.events`, `.model_step`).
- **testing_support**: `tool_loop/calculator.py:25` (`substrate.testing_support.calculator`).
- **examples** (the other examples writer): `src/substrate/examples/README.md:29` names `python3 -m examples.conversation.score`, the wrong module path D2 fixes here. `natural_conversation.py`, `debate.py`, `intel_asymmetry.py` and `prisoners_dilemma.py` import from `conversation/`; 236 and 237 leave those paths working, so they need no change.

## Outside this deck's files and concerns

Found while reading; not carded here.

- `tests/examples/conversation/test_score_command.py:3`, a module docstring naming `python -m examples.conversation.score`; and `process/WORKING_AGREEMENT.md:170`, the same path. Neither file is in this set.
- `spec_references/walkthrough.py:185` prints `usage: python -m examples.spec_references.walkthrough …`, the wrong module path, at run time. It is output, not a docstring, and pass 1 changes no behavior; pass 4 gives each example its own flags.
- `templates/research_sweep.tmpl.md:39` renders an empty `per-turn.md` into a bundle a user creates; the file is written in the user's folder, not tracked.

## Checklist C on cards 229–241

- **C1, C2, C10.** Each card has one scope paragraph naming one change and a checkable property, every section of `../sdd-kit-3/templates/SPRINT_CARD.md`, a signal contract reading "None — behavior-preserving. No tag in `process/signals/current.json` changes.", and six ticked self-review boxes.
- **C3.** No card changes more than two files: 230, 234, 235, 239, 240 and 241 change two; the rest one. Test files changed: 229 and 235.
- **C4, C5, C6.** Each card gives the old and new lines, read from the files at `fbddbee4` (or as an earlier card of this deck leaves them, for 235 and 236), and line counts after. The one path created, `conversation/instruments/exceptions.py`, does not exist at `fbddbee4`. Every test path named exists (`tests/examples/conversation/` holds 7 test files, `tests/examples/spec_references/` 1).
- **C7, C8.** Content assertions are `sed`, `grep`, `wc`, `test` or `python -c`. Commands: `ruff check`, `ruff format --check` on the changed Python files, `mypy` on changed files under `src/substrate`, and the tests that cover the changed files, all with `uv run --locked --extra dev --python 3.12`. Cards changing no Python file run no `ruff` or `mypy`.
- **C9.** No card changes a run record by design.
- **C11.** Every check exits 0 or fails; none counts findings. Probes run on the current tree, without applying any card, all exit 0: `mypy` on the ten source files the cards change ("no issues found in 10 source files"); `ruff check` and `ruff format --check` on those and the two test files; `pytest tests/examples/conversation -q -m "not realmodel"` (31 passed), `tests/examples/spec_references` (4 passed), `test_instruments_scoring.py` (13 passed), `tests/test_installed_public_examples.py` (1 passed); `python -W error::RuntimeWarning -m substrate.examples.conversation.score --help` (exit 0); the `walkthrough` exit-64 check of 238 and 241 (exit 0). Column widths of every new docstring and import line were measured with `awk '{print length}'` on a scratch file of the typed lines (76 to 98); the probe supplied no card text.
- **C12.** No test is removed. 229 narrows one assertion of the probe; the checks it drops name only the two files 230 removes. 235 changes an import, not a test.

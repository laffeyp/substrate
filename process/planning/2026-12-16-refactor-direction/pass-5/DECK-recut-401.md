# Card 401 split into three one-file changes

E5 requires a smaller cut after two stops. Cards 1143, 1144 and 1145 replace corrected 401 without changing its final source. The supervisor owns the superseded marker, build order, active count and downstream references. This deck changes none of those files.

## Source and scope

The source read was `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/j/substrate-ui`, clean at `acc90ce1a6b53f141c7ba2a613323615ab3e6663`. Its immutable sibling substrate is `c20af353`. The corrected card is canonical 401 after planning commit `c1b4263c`; canonical 1003 already carries its interpreter symlink.

The plan's pass 5 and the app form's “What the app bundles” require all import packages of the wheel to be named by installation checks. The wheel list is the existing source of those names. No placement, name or architecture changes here.

| Card | Kind | Only source file changed | Prerequisite | Property |
| --- | --- | --- | --- | --- |
| 1143 | fix | `tests/test_installed_substrate_boundary.py` | 186 | fixture links its interpreter |
| 1144 | finish | `scripts/install-local-substrate.sh` | 1143 | every wheel package is compared and stamped |
| 1145 | finish | `tests/test_installed_substrate_boundary.py` | 1143, 1144 | boundary and two-package fixture check the full result |

## Inventory and coverage

At the source commit, installer lines 57–59 select only `src/substrate`; 82–87 gather that package and `examples`; 147–168 locate and compare those two packages; 177–180 build their distribution contents; 193–201 stamp the core paths and digests; 213 prints the digest. Card 1144 carries all eight corrected-401 replacement blocks.

The test's line 185 creates the environment by copying its interpreter. Card 1143 changes that call alone. Card 1145 carries the remaining ten corrected-401 replacements: `_wheel_packages` before line 38; package comparison at 58–62; module-origin check at 147–149; fixture packages at 167–173 and 194; source inputs and core/topology contents at 240–245; stamp checks at 249–250; distribution contents at 255; stale checks at 321–329. Every instance has one replacement card.

## Intermediate states, checked against source

After 1143 the original fixture still declares only `src/substrate`. Neither source nor installed `examples` exists in that fixture. Both calls to `package_files` return empty maps for those absent folders, so the original examples comparison and distribution expansion remain valid. All verifier assertions are retained.

After 1144 the unchanged fixture's wheel list contains one package. The installer therefore gathers the same source inputs, metadata and distribution bytes as before. The new `packages_sha256` field does not change the digests those fields describe. The test asserts named stamp fields, not an exact set of keys. Its repeated-run stamp comparisons compare runs of the same installer. Its stale-error substring remains part of the new package-specific message. These facts permit the script-only stage without a test exception.

After 1145 the fixture declares and installs `substrate` and `example_topologies`, asserts their digests and makes each stale in turn. The real wheel's eight packages remain selected from its own list: `substrate`, `substrate_assays`, `substrate_command_line`, `substrate_language_models`, `substrate_testing`, `substrate_tools`, `example_topologies`, and the compatibility package `examples`. The final source is exactly corrected 401's result, with the same formatter applied before tests.

No assertion, timeout, default, package, metadata check, provenance check or record check is removed. The two stamps retain identical bytes. No new dataclass or hidden constructor appears. Existing `package_files`, `content_digest`, `require_under`, `_package_contents`, `expected_digest` and the wheel list are reused (rules 11–21, especially 12, 14, 16 and 21).

## Stops and environment

The first stop was managed macOS Python 3.14 copying an executable without its relative shared library. Corrected 401 uses `symlinks=True`; the supervisor reported all six affected tests passing after that correction. Card 1143 isolates it.

The second stop was in the normal hook: sibling substrate lacked ruff, and `wrap_comments.py` parsed empty stdout as JSON. The supervisor reported `No module named ruff`, exit 1, then prepared that sibling with `uv sync --locked --extra dev --python 3.12`, without tracked source edits. The exact command `uv run --project ../substrate python -m ruff check --select W505 --force-exclude --output-format json tests/test_installed_substrate_boundary.py` then returned 0 and `[]`. This is environment preparation, not a card fix. Every replacement requires the normal hook; none permits bypass.

## Checks

Both test stages retain corrected 401's scoped ruff, format, comment, name, type, import and affected pytest checks. The script stage retains shellcheck, name, type, import and affected pytest checks, and the real-wheel content assertion. Its shell/embedded Python has no configured formatter; its exact blocks stand. Both test stages run the formatter before checks. Every stage commits its sole source file through the normal hook. No full pass-close suite is added.

## Downstream references for the supervisor

Replace direct prerequisite 401 with completed replacement chain 1145 in cards 402–407, 409–411, 413, 415, 417, 418, 866 and 1003. In 403's installer context, “as card 401 leaves it” becomes “as card 1144 leaves it”; in 418's test context it becomes 1145. In 1003's note, the interpreter symlink comes from 1143. Keep its `symlinks=True` source unchanged.

Ranges beginning with 401 also need the replacement chain named: 601 (401–583), 851 (401–404), 900 (401–619), 1081 (401 to 420). Cards 408, 412, 414, 416, 419 and 420 retain their existing transitive prerequisites. No old source block in 402–420 needs alteration. The test edits quoted by 418 do not overlap these edits. Later script/test path moves and 1003's extraction retain their expected source.

Update current coverage and dependency rows in `DECK-app-imports.md`, `DECK-app-scripts-a.md`, `DECK-app-scripts-b.md`, `DECK-app-tests-backend.md`, `DECK-backend-a.md`, and `DECK-closing-a.md`, together with BUILD-ORDER and the active count. Historical search output and read records can retain 401 as history. CHUNKS' original group range is historical allocation; its current execution guidance must not imply 401 will be built.

## Read and probe record

The supervisor's final original-text audit found 27 long lines of DIRECTIONS absent from the writer's tool outputs. The first card versions were therefore written before the required complete directions were present. On the supervisor's instruction, the writer read DIRECTIONS alone with `cat`, with both output budgets set to 12,000 tokens, through direction 25's final line. The writer then reread all three cards in full, deleted each own card with a separate hand `apply_patch`, and added each whole card again by hand with the complete directions in context. No source changed. The inventory below describes the completed reading record, not a claim that the first writing met the read prerequisite.

The first tool read was one full `cat standards/python-form.md`, through its final Tooling line. Read in full: RUNBOOK, directions, plan, process, both forms, form template, all CHUNKS lines 1–1969; all authored kit text excluding `_prior-2026-10-29`, generated caches and the binary image fixture; canonical 401 and 1003; 137 and 186; DECK-app-imports; both changed source files with full `cat`; the immediate import-alone test and normal hook. The kit includes its four foundations, grammar, templates, examples, library, handoffs and top-level documents, not just AGENTS.

Fact-scoped reads: app WORKING_AGREEMENT lines 1–12 and 457–506; searches for changed-file rows found none. Other decks' matching group/file lines; prerequisites of 402–420, and full 418 for its shared-file edits; sibling wheel table and UI pin; the pre-commit configuration. Read commands were `cat`, bounded `sed`, `rg`, `wc`, `nl`, and git status/revision/diff checks. No context compaction occurred.

Truncations were recovered from originals: plan by its own full cat; AGENTS and the sprint template by separate full reads; ADDENDUMS' middle by lines 110–190; DECK-app-imports' middle by lines 130–150, 145–390 and 391–530. The visible beginning and end of each truncated result were retained, and the missing ranges reread. The broad downstream search was narrowed to `rg -n '\b401\b'` over cards, recovering all 401 references without truncation.

Inventory commands included `rg --files` for kit/card paths, `rg -n '^## |installed_substrate|install-local'` on the agreement, `rg -n -A 4 '^## prerequisites'` over 402–420, `rg -n 'app-imports|\b401\b|install-local-substrate|test_installed_substrate_boundary'` over decks, and the narrowed 401 search above. The card/deck matches are enumerated in the downstream section. Source `git status --short` printed nothing; `git rev-parse HEAD` printed the hash above. No independent execution probe ran. No card was applied to any tree, no source edited and no commit made. All four planning files were written by hand with `apply_patch`.

C11a: ran `sh -c '! grep -n "examples" scripts/install-local-substrate.sh'` on unchanged J source. It returned 1 and printed lines 86, 87, 166, 167, 168 and 179, so the negative assertion detects the old form. After writing, read the sibling's complete `scripts/format_staged.sh` to confirm it selects Python, JavaScript/CSS and TypeScript files, not shell heredocs. The pre-commit configuration likewise applies ruff only to Python files. Planning status lists only the three new cards and this new deck as this writer's changes.

## Independent review and integration of the recut

2026-12-20: `reviewer_recut_401` passed 1143, 1144 and 1145 with zero correctness findings. Report: `/private/tmp/pass5-review-recut-401.md`. The supervisor updated the downstream references listed above, the build order and current deck rows by hand, superseded 401 and recorded 634 active cards. No replacement code changed after review. Original-reading and first-standard-read checks were verified from both transcripts, and card writes were hand patches. Runtime execution remains the builder's work; no card was applied during writing or review.

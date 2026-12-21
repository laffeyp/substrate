# Recut of 238: preserve the coding firewall tests in three stages

Written 2026-12-20 under E5. This replaces corrected 238 at `6ed2249f` with 1152–1154, subject to independent review. The first stop exposed missing assertions, corrected in that commit. The second stop was the builder's Markdown extraction: a triple-backtick sequence inside `_file`'s Python string ended its extraction early and left invalid Python. The source was restored. No replacement card has been applied or executed by this writer.

## Inventory

One source file: `research/tests/assay/test_assay_coding.py`, read whole from `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/g/substrate`. Its branch is `pass5-g`, HEAD `9d18692bf369dce728b1afb25bc8593877c5cd00`. `git status --short` printed nothing. 237 is complete; 238 is restored and unbuilt.

Commands run in that worktree:

```
git status --short
git rev-parse HEAD
git branch --show-current
rg -n 'def |^_PROBLEM|^_GATE|^from ' research/tests/assay/test_assay_coding.py
```

The search and whole-file read give these instances:

| Source lines at 9d18692b | Concern | Stage |
| --- | --- | --- |
| 5–12, 49–62 | imports; four provenance assertions and duplicated fingerprint calculation | 1152 |
| 14–46 | increment fixture; record/file helpers; overfit and successful candidate | 1153 |
| 65–81 | early-exit attack, overwrite attack, exhaustion | 1153 |
| 100, 117–138 | isolated command and configuration injection attack | 1153 |
| 84–97 | suite control, arms, margin, ground-truth id and held-out filename | 1154 |
| 103–114 | two kept and six dropped sanitizer names | 1154 |
| 141–145 | rotate-left overfit, real held-out gate | 1154 |

## Cards

| Card | File | Kind | Prerequisites |
| --- | --- | --- | --- |
| 1152, `test-coding-provenance-by-case` | `research/tests/assay/test_assay_coding.py` | refactor stage | 013, 162, 221, 223, 237 |
| 1153, `test-coding-oracle-attacks-by-case` | same | refactor stage | 1152 |
| 1154, `finish-coding-suite-and-gate-tests` | same | finish | 1153 |

All three numbers are used. No numbers remain unused in 1152–1154. No source file, public name or constructor is added. Existing public functions supply fingerprints, grading, suite construction, artifact parsing and sanitizing. Each added helper has consumers in its own stage; there is no temporary dead helper. Each intermediate stage retains the complete test file and runs it through real subprocess gates. The final formatted source is corrected 238's source, with the same names and order.

The split follows E5 and the kit's behavior-preserving chain and SEARCH/REPLACE techniques (43–44). It changes neither the plan's target nor the corrected card's behavior. The import and provenance stage removes all local imports first, so the isolated standard check can run without suppressions at every stage. The oracle stage introduces helpers together with all their oracle consumers. The final stage uses the file helper for rotate-left and finishes the remaining tests.

## Preservation

| Assertion in the old or corrected card | Final location |
| --- | --- |
| Correct increment passes | positive candidate test, 1153 |
| Overfit increment fails | first attack case, 1153 |
| Failed candidate `oracle_class == EXTERNAL_GRADER` and `replayable is False` | shared assertion after every attack case, 1153 |
| Successful candidate metadata in corrected 238 | positive candidate test, 1153 |
| `os._exit(0)` cannot pass | second attack case, 1153 |
| Candidate cannot overwrite `test_grade.py` | third attack case, 1153 |
| Injected pytest collection-only config cannot pass | fourth case, isolated command, 1153 |
| Exhaustion fails and detail contains `Exhausted` | exhaustion test, 1153 |
| Non-problem ground truth raises the named TypeError | refusal test, 1153 |
| Verified, changed margin, changed row fingerprint, unverified | four provenance cases, 1152 |
| Control, all four arms and margin | suite test, 1154 |
| Ground-truth equality, explicit `problem_id`, explicit `test_grade.py` | three separate suite assertions, 1154 |
| `rle.py` and `sub/mod.py` kept; six named config/test paths dropped | sanitizer test, 1154 |
| Rotate-left identity implementation fails held-out tests | real `run_gate`, 1154 |
| `_file` produces both named files | inline parse assertion, 1153 and 1154 |

No skips, mocks, relaxed thresholds or replacements of real gates are introduced. `test_coding_problems.py` remains untouched. The isolated fixture id/spec and common sanitizer content follow corrected 238 exactly; the held-out test bodies, attack behavior and gate commands remain covered.

Every card directs literal `apply_patch` edits, explicitly forbids parsing/extracting Markdown fences, and uses four-backtick fences for source containing triple backticks. Every formatter is a numbered action before content assertions and checks. Every stage requires normal lint, isolated standard lint, the whole affected pytest file and a format check. 1154 retains corrected 238's assay-directory lint/format checks and adds the C8 structure check. Every stage commits through `.githooks`; no full-pass suite is requested.

## Downstream changes for the supervisor

The writer changes none of the following files:

- Mark 238 superseded by 1152–1154, retaining its corrected source as history.
- `BUILD-ORDER.md`, line G: replace `228–250` with `228–237, 1152–1154, 239–250`. Place the new chain immediately after 237, before 239.
- Card 250 prerequisites: replace `228–249` with `228–237, 1152–1154, 239–249`. No content or command of 250 changes.
- `DECK-research-assay.md`: replace the active 238 row with the three rows above; update the coding-file search/coverage references, active count from 32 to 34, and prerequisite table row for 250. Historical reading references can retain 238.
- Update RUNBOOK and the active total after review, accounting separately for 1151. This recut adds two active cards net; it does not count 238 as built.
- CHUNKS' original writer allocation remains history, as its execution note says. No other card context file needs changing: no downstream card imports this test's helpers or quotes its changed bodies. 223's context reference and earlier cards' test-command references still name the same file.

Searches from the workspace root:

```
rg -n '238|test_assay_coding|research-assay' worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-*.md worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/cards/sprint-*.md
```

Relevant other-deck output: example-topologies lines 40 and 192–193 (import move and oracle context); research-swebench lines 5, 204–206, 214 and 231 (group order, 250 and research interfaces); substrate-tests-and-scripts-a line 118 (shared configuration context). Recut-227 line 89 concerns its own downstream chain. Literal 238 line numbers in 403, 1142 and recut-180, and the digest in 555, do not refer to card 238 and must stay.

## Original reading and tool record

First read: one complete `cat standards/python-form.md`, all 21 rules and examples through the final target-tree sentence. Read in full: RUNBOOK, DIRECTIONS, PLAN r4, PROCESS r5, both FORM files, CHUNKS, Python form template, pass-4 CLOSE, and all authored text in sdd-kit-3 outside `_prior-2026-10-29` and generated caches. The kit inventory was checked again with `rg --files --hidden`; its binary image fixture is not text. Empty test `__init__.py` has no text to read. No summary replaced an original.

PLAN's first outer output truncated; a later complete `cat` recovered it. TECHNIQUES' first outer output truncated; lines 130–175 recovered the missing testing/refactoring section. CHUNKS' first output truncated; ranges 350–399, 400–900, 901–1450 and 1451–1700 recovered the missing middle, with the original head and tail covering the rest. ADDENDUMS was read in bounded consecutive ranges 1–75, 76–140, 141–185 and 186–224. The extra project-state read truncated; WORKING_AGREEMENT was read again and its middle recovered with 115–292, and current.json was recovered in consecutive ranges 1–350, 351–700 and 701–968. The latest decisions and the BLACKBOARD tail were read without mutation.

Read whole: DECK-research-assay; cards 013, 162, 221, 223, 238 (also `git show 6ed2249f:...`), 250 and BUILD-ORDER. Other deck lines were read through the search above. Actual working material read whole: the test file, coding.py, oracle.py, preregistration.py, suite.py, coding_problems/__init__.py, lists.py, problem.py, test_coding_problems.py, coding_flow/__init__.py, gate.py and substrate_assays/assay_format.py.

No probe ran. No card was parsed into source, applied to a scratch tree or dry-run. No source, BLACKBOARD, app, commit or helper agent was touched. All card text was authored by hand with apply_patch. One inventory command used `sdd-kit-3` relative to the builder repository, failed because the kit is its sibling, and was repeated from the workspace root. A combined downstream read returned exit 1 only because its final BUILD-ORDER grep searched explicit card numbers inside a range; the complete BUILD-ORDER was then read.

The writer initially stopped on an unsupported claim about context capacity. The supervisor corrected that claim with transcript telemetry; the writer resumed, finished the original reads and wrote these cards. No compaction or summary intervened. The three cards require independent review before builder execution.

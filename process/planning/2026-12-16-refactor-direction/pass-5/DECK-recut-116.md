# Recut of card 116: testing-and-commands

This is the E5 replacement of 116 after its second stop. Two cards replace its two source modules; neither changes tests or any other source. The source baseline is `76ec9492` in `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/d/substrate`, branch `pass5-d`, including corrected 115. The planning checkout supplies the cards, not the source baseline. `git diff 76ec9492 -- src/substrate_testing/conformance/record_checks.py src/substrate_testing/conformance/performance.py` returned no output when read.

## Concerns from the plan

Pass 5 brings the conformance package to rules 11–21 as it leaves the library. The form places these modules in `substrate_testing/conformance/`. Card 112 already made that move. The remaining work of 116 gives checks one name and number, uses existing shared run and record reads, types ignored inputs, and gives local values names that state what they mean. Every topology, condition, verdict, detail, timing bound and the performance reference topology remain.

## Inventory and searches

Commands below ran in the D worktree against the two unchanged baseline modules.

`rg -n 'Any|CheckResult|Status\.|glob|rate =|admission|def ' src/substrate_testing/conformance/record_checks.py src/substrate_testing/conformance/performance.py` returned the following instances. Function lines and finding lines are the baseline's.

| Module and lines | Instance | Card |
| --- | --- | --- |
| `record_checks.py`: 30–46, 49–81, 84–97, 100–126, 129–137, 140–155, 158–182, 185–230 | Eight checks repeat their number and name in verdict construction | 1124 |
| `record_checks.py`: 50, 101, 186, 189 twice | Five ANN401 findings: doubler input, count-list input, one-count input, refusing builder input and result | 1124 |
| `record_checks.py`: 50–55 | Duplicate doubling body; corrected 115 supplies `DOUBLER` | 1124 |
| `record_checks.py`: 66–67, 85–87, 206–207 | Run/read/filter sequences use the shared functions from 115 | 1124 |
| `record_checks.py`: 160–165 | Local segment search and byte truncation; use existing `hot_segment`, retain the physical-line count from its raw bytes, then mutate | 1124 |
| `record_checks.py`: 140–155 | Floor 40,000 and check identity gain one home for 117 | 1124 |
| `record_checks.py`: 208–217 | Check 17's missing-trigger-id `get` and equality semantics must survive | 1124 |
| `performance.py`: 34, 43 | Two ANN401 findings on ignored inputs | 1125 |
| `performance.py`: 69 | Admission 4096 gains its module constant | 1125 |
| `performance.py`: 67, 71–73 | `topo` and `n` become `topology` and `appended`; keep nonpositive-elapsed fallback | 1125 |

The exact isolated baseline check was:

```
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance/record_checks.py src/substrate_testing/conformance/performance.py
```

Exit 1; seven ANN401 findings, exactly the five and two listed above. No other finding. This is an inventory, not a passing check.

The original absence assertion was run on the baseline:

```
sh -c '! grep -nE "CheckResult\(|Status\." src/substrate_testing/conformance/record_checks.py'
```

It exited 1 and printed the verdict constructors and status members in all eight checks, at lines 36–45, 74–80, 92–96, 118–125, 134–137, 144–153, 171–180 and 219–228. Thus the absence assertion fails while the old form stands (C11a).

Reading the original 116 found the second-stop cause: `_tear_the_tail(root) -> int` both wrote bytes and returned an expected count. Reading the baseline found two other conditions 116 had simplified: `max` in check 12, and `rate >= floor` in check 15; the recut preserves both. Reading `performance.py:72` found its nonpositive-elapsed branch, which the original 116 removed; the recut keeps it.

## Cards and order

| Card | Slug | Kind | Source | Prerequisites |
| --- | --- | --- | --- | --- |
| 1124 | the-record-checks-use-shared-parts | finish | `src/substrate_testing/conformance/record_checks.py` | 112, corrected 114, corrected 115 |
| 1125 | the-performance-probe-names-its-inputs | finish | `src/substrate_testing/conformance/performance.py` | 112, 114, 115, 1124 |

Each module has exactly one finish card. The record module can use the unchanged public performance function after 1124. After 1125 both replacements are complete and 117 can read `PERFORMANCE_FLOOR`. All checks of 116 are carried across: the absence assertion in 1124; isolated rule checks for each finished module; normal lint and format on each changed file; package mypy; the complete conformance test folder and structure test; the no-performance observation command. No full suite is added. Both builders must use the normal commit hook.

The supervisor applied these replacements after review, outside the writer's permitted files:

1. Build order: replace `115 → 116 → 117` with `115 → 1124 → 1125 → 117`, all in substrate. Mark 116 superseded by 1124 and 1125; never execute it.
2. Card 117: replace prerequisite `116` with `1124, 1125`; change its record-check context from “as card 116 leaves it” to “as card 1124 leaves it.” `PERFORMANCE_FLOOR` is supplied by 1124.
3. Card 123: replace prerequisite `116` with `1124, 1125`.
4. Card 124: replace prerequisite `116` with `1124, 1125`.
5. The testing-and-commands deck: replace the 116 execution row with these two rows, move record-check coverage to 1124 and performance coverage to 1125, and expand prerequisite ranges that include 116 accordingly. Card 115's forward note about its shared names points to 1124.
6. Card 137's prerequisite list names the complete line D, including 029 and both replacements. The runbook records 630 active cards: the original 629, less superseded 116, plus its two replacements.

## Cross-package

No file outside the two source modules changes. The modules import core parts, record readers and projections; no imported package in these lines is scheduled to move in this recut. Their relative imports of `result`, `run_checks` and `performance` retain their homes. Card 117 consumes the new public `PERFORMANCE_FLOOR` from the command-line package; its source edits stay in 117. Cards 123 and 124 consume completion of both modules, as listed above.

`rg -n 'testing-and-commands' pass-5/DECK-*.md` in the planning folder identified references in core-and-models, tools, closing-a and research-swebench, besides this group's deck. The relevant core-and-models and tools decks were read whole. Closing-a assigns old-path removal to 1081, runbook words to 1085 and working-agreement rows to 1087; none changes this recut. The research-swebench occurrence records its reading list.

## Grounds and preserved behavior

Rule 14 and Meyer command/query separation settle the torn-tail change: the caller reads the original bytes and counts their physical lines; `_tear_the_tail` receives those lines, mutates only and returns `None`. The independent expected count, original truncation expression and two replay verdicts remain. No new parser or result type is needed (rule 12).

The independent review of 1124 and 1125 on 2026-12-20 found one defect: deriving the expected count from `read_record` would let a reader that omitted the same complete frame before and after damage pass. Card 1124 was corrected to count raw physical lines, as the source did. Card 1125 passed review. The transcript checks confirmed hand-written card edits, full reads of both changed source files, the full standard first, and no compaction. The builder's execution is the next check; the review is not repeated.

The shape of the recut follows E5 and C3: one existing module per card. The original design remains, including corrected 114's ordinary `Check` and corrected 116's `get`/list handling. No new annotation-generated constructor appears. Existing dynamic frozen `Beat` Structs and heterogeneous output types stay. No unavoidable behavior difference was identified; the recut rejects 116's removed elapsed-time fallback and retains the original maximum and floor comparisons.

## Reading and limits

Read the standard first in full, then the runbook, directions, plan, checklist, both forms, standard template, CHUNKS, the nonhistorical kit text and example source, the three named decks, corrected cards 112, 114, 115, 116 and downstream 117, 123, 124. Long planning reads were recovered in consecutive ranges after tool truncation. Both changed source files were read whole, separately, from D. Corrected `run_checks.py`, `result.py` and both conformance test files were read whole from D. The record reader was read whole; provenance was read through line 85, divergence through line 70 and replay at lines 141–170 for their cited interfaces. The kit's PNG fixture was identified as a one-pixel grayscale image; it supplies no card text.

No context compaction occurred. The writer initially stopped on an unverified capacity claim, withdrew it when the supervisor supplied measured context capacity, and resumed the original reading. No work from incomplete reading was used.

The writer ran no probe, applied no card to any source copy and tested no new source. Only inventory and the required baseline absence check ran. The builder runs each replacement's checks. The writer made no source edit, test removal, commit, BLACKBOARD entry or app operation. The supervisor corrected the review finding and updated build order and downstream references in the commit that records these replacements.

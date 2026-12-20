# Deck: stop the record follower after its test

Card 1151 repairs one worker leak in `tests/record/test_record_runs.py`. It runs after 338 and before 339 in substrate. Source read: `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/h/substrate`, branch `pass5-h`, commit `e1bde6452573c328ed9028863f49e5a60ab6d675`; `git status --short` returned no output. No card was applied and no source was edited.

## Concern and inventory

Direction 29 requires repair of the fault found during this pass. Standard 20 requires every concurrent worker to have an owner that stops or waits for it. Pass 5 applies rules 11–21 to the tests.

The supervisor reported that card 339's record suite failed `test_a_held_record_is_read_once`: two opens instead of one. Its controlled diagnostic observed nine opens of the former test's temporary record by Thread-1 and one legitimate MainThread open of the committed record in 10 ms. Isolated reader and projection calls opened once. These observations are the supervisor's evidence, not a probe run by this writer.

Full source reading confirms the cause: lines 27–31 attach a follower and start a daemon thread; lines 44–49 observe it but never stop or join it. `LiveRecord.follow` loops forever unless its optional predicate returns true after an event. An idle follower cannot be stopped reliably with that predicate on an assertion/error path.

Searches, from the workspace root unless stated otherwise:

- `rg -n 'test_record_runs|substrate-tests-and-scripts-b' worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-*.md worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/cards/*.md` returned the old deck's no-change row at line 88, card 184's pytest command at line 200, and card 349's deck reference at line 24. No earlier card edits this file.
- In the H worktree, `rg -n 'create_subprocess|Popen|terminate\(|wait\(' tests/support tests/record` returned only `tests/support/live_events.py:63`, its stop-event polling loop. Full reading shows that helper uses `read_new`, not `follow`; using it would change this test's responsibility.
- `nl -ba tests/record/test_record_runs.py` confirmed the import block at 7–15 and test body at 25–49.

## Card and coverage

| Card | Kind | File | Prerequisites | Runs before |
| --- | --- | --- | --- | --- |
| 1151 — stop-the-record-follower-after-its-test | finish / bug repair | `tests/record/test_record_runs.py` | 338; 331 and 332 built | 339 |

The original no-change coverage row for `test_record_runs.py` is superseded by this card. All original test operations remain; three parameter cases add evidence of cleanup after an assertion, runtime error and cancellation exception, and a fourth case cancels the owner during cleanup. No other file requires a source change.

## Grounds and preservation

The test owns an asyncio subprocess running the existing public `attach(..., poll_ms=1).follow()`. Its ready message follows attachment and precedes the first Runtime run. The parent collects sequence numbers, preserving exact ordered comparison, and retains the original five-second observation window after the final run. Each original pause/resume operation, input and status remains. The final drain also includes numbers already written beyond the expected count.

The owner has a `finally` covering the ready wait and the entire test body. It kills a still-running child and awaits its exit. The child has no descendants and writes only the few sequence numbers of this fixed topology. Stderr remains visible. This retains public follow semantics without changing the library or substituting read_new. The three cleanup cases fail while the real follower polls an empty record, proving that cleanup does not depend on another event. A completed process has a returncode before the next test starts.

Grounds: project direction 29 and the demonstrated leak; standard 20 ownership, 21 public-interface testing and 12 reuse; kit hard rules 3 and 6; installed Python 3.12 `asyncio.subprocess.Process` and `create_subprocess_exec` source. The writer inspected those two definitions with `uv run --locked --extra dev --python 3.12 python -c 'import asyncio.subprocess, inspect; print(inspect.getsource(asyncio.subprocess.Process)); print(inspect.getsource(asyncio.subprocess.create_subprocess_exec))'`. `wait` awaits process exit; `kill` delegates to the process transport; PIPE stdout is a stream reader. No new dependency, class, dataclass or product API.

## Checks and downstream metadata

Card 1151 formats first, then runs its content assertion, configured lint, isolated standard lint, format check, follower/source-agreement tests in one process, then record-suite/structure checks. The normal hook is mandatory. All commands require exit 0; no full pass suite. The card text has not been executed, formatted as Python or applied to any tree; execution is the builder's work.

The supervisor must insert 1151 between 338 and 339 in BUILD-ORDER, add one active card to the current count, assign this file's coverage to 1151, and record this additive E5/direction-29 repair. Card 339 is not superseded. Card 332's assertions and helper stay unchanged. No cross-package source or app change.

## Reading and probes

The first read was the full `standards/python-form.md`, with all 21 rules and examples through its final line. Then read in full: runbook, directions, plan r4, checklist r5, both forms, CHUNKS, the form template, every authored kit text outside `_prior-2026-10-29` (including lib, templates, grammar, foundations, handoffs, example source/tests/sprints/vocabulary/text fixtures), the tests-and-scripts-b deck, cards 331/332/339, the target test, `record/live.py`, `test_record_sources_agree.py`, `opened_segments.py`, `tests/support/pause_resume.py`, `tests/support/live_events.py`, H's pyproject and hook, pass-4 CLOSE, canonical substrate working agreement and current signals. Relevant other-deck/card references were read by the search above. The latest canonical blackboard decisions and its full 60-line tail were read.

Some large command results truncated: the directions, plan, CHUNKS, ADDENDUMS, example README, working agreement, blackboard tail and signals. The directions were initially missed in the recovery: the supervisor's original-text audit found 27 absent long lines after the first card was written. On that finding, the writer read DIRECTIONS alone in full with both output budgets set to 12,000 tokens, reread card 1151, deleted it and rewrote it whole by hand with separate apply_patch calls. The rewritten card keeps the same source edits and checks. The other omitted spans were recovered before the first deck was written. No context compaction occurred. No behavioral probe or source execution was run; only source inspection and the installed standard-library lookup above. No source edits, commits, BLACKBOARD writes, app operations or child agents.

No card or repair row is left unwritten. The build remains outstanding.

## Independent review and correction

2026-12-20: `reviewer_record_follower` reported one blocking ownership finding, recorded in `/private/tmp/pass5-review-record-follower.md`: cancellation during a bare `process.wait()` could propagate before exit was observed. The supervisor corrected the card by retaining a wait task, shielding it until completion and propagating cancellation afterward. A fourth cleanup case invokes `Task.cancel` while the external process wait is held, then releases that wait and verifies cancellation and process exit. Existing success and body-error cases remain. The supervisor checked the correction against the finding and verified both agents' full first standard reads, recovered originals, permissions and hand-only card writes. No second review or source execution was substituted for the build.

BUILD-ORDER now places 1151 between 338 and 339; 339 and 349 name it as a prerequisite, and this file's coverage belongs to 1151. This is one additive direction-29 repair, so the active count increases from 636 to 637. No existing card is superseded.

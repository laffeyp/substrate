# Deck: recut of corrected 180

Two one-file stages replace the work of corrected 180. This deck and cards 1141–1142 change no source. The source read was `/private/tmp/claude-501/s/501545528651/scratchpad/build/p5/f/substrate`, branch `pass5-f`, clean at `e95fa342e9a3a2b8734b185fad9ffba371ada62e`. The canonical card read was corrected 180, including its E5 preservation correction. Card 180 and downstream references remain untouched for the supervisor.

## Concerns and inventory

The plan's pass 5 moves example-topology tests with their modules and applies rules 11–21, especially rule 21. Corrected 180 puts model-step behavior in `tests/example_topologies/tool_loop/test_model_step.py`. The first build stop found lost preservation assertions; corrected 180 restored them. The second stop was extra blank lines at EOF after removal of old tests. The recut separates the replacement module from removal of the old locations, with a scoped formatter before each format check.

Commands run against the source above:

```sh
git -C /private/tmp/claude-501/s/501545528651/scratchpad/build/p5/f/substrate status --short
git -C /private/tmp/claude-501/s/501545528651/scratchpad/build/p5/f/substrate rev-parse HEAD
rg -n '^async def test_|^WRAP_UP_REPLY|^TOOL_LISTING|^from ' /private/tmp/claude-501/s/501545528651/scratchpad/build/p5/f/substrate/tests/example_topologies/tool_loop/{test_model_step_wrap_up.py,test_tool_loop.py}
```

Status printed nothing; HEAD printed the commit above. The search found the wrap-up test at line 23 of the 29-line `test_model_step_wrap_up.py`; the three tests of `test_tool_loop.py` begin at 143, 185 and 321. Its unused-after-move imports are lines 8–10; its wrap-up constants are 315–316. All other tests stay. Whole-file reading found the blank-line boundary after the second test (237–238), and the retained final assertion at 312 before the tail to 365. A read-only byte inspection showed both current files end in exactly one newline.

| Instance | Card | Result |
| --- | --- | --- |
| Existing wrap-up test and model-step cases, `test_model_step_wrap_up.py:1–29` | 1141 | Move to `test_model_step.py`, replacement exactly from corrected 180 |
| Refusal and repair, `test_tool_loop.py:143–238` | 1142 | Remove only after the corresponding integrations pass in 1141 |
| Native/text wrap-up, constants and tail, `test_tool_loop.py:313–365` | 1142 | Remove after 1141; retain line 312 and its single newline as EOF |
| Three imports, `test_tool_loop.py:8–10` | 1142 | Remove when their final users move |

## Cards and order

| Card | Slug | Kind | File | Prerequisites |
| --- | --- | --- | --- | --- |
| 1141 | a-step-of-the-model-is-tested-by-what-it-asks | finish/move | `test_model_step_wrap_up.py` → `test_model_step.py` | 076, 179 |
| 1142 | remove-the-model-step-tests-from-the-old-file | retarget/remove | `test_tool_loop.py` | 1141 |

1141 adds the destination checks before 1142 removes the old locations. The temporary duplicate coverage is intentional. No runtime behavior or test assertion differs from corrected 180; only stage boundaries and scoped checks differ. No plan gap or new module name was chosen.

## Preservation

The refusal integration runs `exit 3`, checks finalised status and the actual exit code, and checks the marked final-answer list. Repair checks `[3, 0]`, finalised status, the exact final-answer list, VERIFIED and resilient. Both native and text wrap-up integrations run two calls under `pytest.mark.timeout(15)`, check finalised status, offered tools `[2, 2]` or `[]`, the exact final answer, no tool listing in the final prompt, and the task in that prompt. The old marked/unmarked wrap-up cases remain parameterized. All tests outside these moved behaviors remain untouched in 1142. Neither card changes defaults, settings, product code or run records.

Rule 12 reuses `Remembers`, `USAGE`, `recorded`, `file_and_shell_tools`, the public event types and `score_agency`; the cards name these parts. The new tests replace only the outside model and use the actual tool loop, commands and record reader.

## Cross-package and downstream references

No file outside the two tests changes. Imports point to the already moved `example_topologies`, `substrate_language_models`, `substrate_tools`, `research.assay.agency` and existing test helpers. Card 183 later moves the `recorded` import; 1141 deliberately keeps its old home for that card.

Read 181, 182 and 183 in full. The exact search was:

```sh
rg -n '180|recorded_events|test_model_step' worktrees/pass5/substrate/process/planning/2026-12-16-refactor-direction/pass-5/cards/sprint-{181,182,183}-*.md
```

Required supervisor edits after independent review:

| Card and line | Old | New |
| --- | --- | --- |
| 181:17 | `- 180 (takes the model's step out of test_tool_loop.py)` (path is backticked in the file) | Replace 180 with 1142; keep the explanation |
| 182:16 | `- 180, 181 (take the model's step and the tools' own tests out of the older files)` | Replace 180 with 1142 |
| 183:16 | `- 165, 169, 170, 173, 175, 180, 182 (the last cards that write an import of the old module)` | Replace 180 with 1141, the card that writes that import |

No downstream code block needs a change: 181 sees the same remaining tests, 182 sees the same file allocation and still ends with five test files, and 183's command matches `from tests.support.recorded_events import recorded` in the new module. BUILD-ORDER must replace 180 with 1141 then 1142 before 181; the supervisor handles that and supersession of 180.

## Checks and reading record

The original absence check was run on today's code:

```sh
sh -c '! grep -nE "achat_tools|model_step" /private/tmp/claude-501/s/501545528651/scratchpad/build/p5/f/substrate/tests/example_topologies/tool_loop/test_tool_loop.py'
```

It exited 1, printing lines 9, 148, 157, 160, 171, 192, 206, 209, 220, 334, 341, 348 and 352. C11a therefore rejects the old form. Both cards retain the original affected pytest pair, add the structure check, and scope lint/format to their changed files; the full standard's applicable codes run without ignores on finished `test_model_step.py`. INP001 is excluded for tests as the standard directs. Neither card finishes the remaining old `test_tool_loop.py` bodies; 181–182 do that. Both use the normal commit hook.

The standard was the first read, in full. Planning documents, forms, template, CHUNKS, kit excluding `_prior-2026-10-29/`, example deck, other decks' matching lines, 178–183 and both source tests were read. Truncated combined reads required recovery. The supervisor's transcript audit identified missing long lines in README.md, CLAUDE.md, process-not-prompt-research.md, PRINCIPLES.md, BOOTSTRAP.md and RUNBOOK.md; each was then read separately in full. Both new cards were reread and rewritten in full by hand after recovery. An initial combined delete/add patch failed because the tool refuses two operations on one path; separate delete and add patches then completed each rewrite. The final cards correct the staging command and source line ranges. No context summary occurred.

No probe supplied card text; no replacement code was executed or applied to a tree. The byte inspection was read-only; its first invocation used an unavailable `python`, then `python3` succeeded. No app was started or stopped. The writer made no commits. No card row remains unwritten.

## Independent review and supervisor corrections

2026-12-20: `reviewer_recut_180` passed both replacement cards against the built source and corrected 180. Its report is `/private/tmp/pass5-review-recut-180.md`. The three findings were the downstream prerequisites listed above; the supervisor corrected all three by hand, superseded 180, changed BUILD-ORDER and the example deck, and named the replacement prerequisites in 186. No replacement test code changed after review. The review confirmed every quoted old block matches once, 1141's new module equals corrected 180, and its lint and format checks pass over standard input. Runtime execution remains the builder's work.

The supervisor verified each agent's first full standard read and full-access permissions, recovered missing original text by transcript audit, and verified the writer used hand patches for card writes. Both cards were rewritten after that recovery. The active deck grows from 631 to 632 cards.

# Deck: substrate-ui, cards 221–250

The group is the 8 files `CHUNKS.md` lists under "substrate-ui", all in substrate-ui. Inventory commit: substrate-ui `f188eacc9b32c615c4de657bf8a491338f8e2b68` (`pass6`). Substrate for install checks: `worktrees/pass6/substrate` branch `pass6`, with cards 001–130 built. Cards 229–250 are unused in this block.

## Concerns (plan pass 6, FORM-substrate-ui, T0)

Pass 6 removes every deprecated substrate form substrate-ui no longer uses. `FORM-substrate-ui.md`, "What pass 6 changes": no folder of the app tree moves; the eight production and test files already use no deprecated form except `Runtime.run` on a `Runtime` the code holds, which T0 and the plan keep (`dispatcher.py`, `run_table.py`, `one_shot_runs.py`, and the five tests that call `runtime.run(` the same way).

This group writes no substrate-ui source edit when substrate pass 6 is built first and `bash scripts/release/install-local-substrate.sh` installs that tree. Each card records that fact and runs the tests that cover its file.

## Inventory searches (A2)

Run from repository root `worktrees/pass6/substrate-ui` at commit above. Paths are only the eight group files after `--`.

| Command | Output at inventory (exit 1 = no match) |
| --- | --- |
| `git grep -nE 'from substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- <8 paths>` | no output |
| `git grep -nE 'inject_event|append_at_rest|resume_event=|as_fragment|Topology\.external' -- <8 paths>` | no output |
| `git grep -n 'runtime\.run' -- <8 paths>` | eight lines (held-`Runtime` pattern; see A3) |
| `git grep -n 'resume_with' -- topologies/session/turn_execution/dispatcher.py tests/topologies/session/test_session_topology_failure_modes.py` | six lines (new form for later turns) |

## Instances (A3)

| Path | Line | What is there | Card |
| --- | --- | --- | --- |
| `backend/applications/one_shot_runs.py` | 433 | `await runtime.run(topology, name=run.application)` on `ApplicationRun`'s attached `Runtime` | 221 |
| `topologies/session/build_and_review_runs/run_table.py` | 160 | `lambda runtime: runtime.run(topology, name=name)` on a worker-thread `Runtime` | 222 |
| `topologies/session/turn_execution/dispatcher.py` | 74 | `runtime.run(topology, name="session")` in `_run` for a fresh record | 223 |
| `topologies/session/turn_execution/dispatcher.py` | 80 | `runtime.resume_with(topology, Initial(SESSION_INPUT, event))` in `_resume` | 223 |
| `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` | 76 | `runtime.run(_minimal_interrupt_topology())` on a local `Runtime` with `start_producer` | 224 |
| `tests/topologies/session/session_inputs/test_interrupt_pending.py` | 155 | `runtime.run(session)` via `threads.run_on_worker` | 225 |
| `tests/topologies/session/test_interrupt_end_to_end.py` | 79 | `runtime.run(topology)` with `start_producer(Initial(SESSION_INPUT, …))` | 226 |
| `tests/topologies/session/test_reply_and_return.py` | 181 | `runtime.run(topo, name="session")` on a held `Runtime` for hard interrupt during tool | 227 |
| `tests/topologies/session/test_session_topology_failure_modes.py` | 166 | `runtime.run(topology)` in `_run_interrupted` | 228 |
| `tests/topologies/session/test_session_topology_failure_modes.py` | 132, 216, 248, 262, 339 | `Runtime(…).resume_with(…, Initial(SESSION_INPUT, …))` | 228 |

No other instance in the eight files names a pass-6 removal target.

## Cross-package (A6)

| Item | Note |
| --- | --- |
| `worktrees/pass6/substrate` pass 6 cards 001–130 | Must be built before any card here; removes deprecated modules and re-exports the eight files never imported. |
| `bash scripts/release/install-local-substrate.sh` | Run from substrate-ui root before card 221; puts the built substrate into the app venv. |
| No file outside the eight | This group edits nothing else in substrate-ui or substrate. |

**Build order.** After `DECK-src.md`, `DECK-tests-runtime.md`, and `DECK-tests-other.md` cards 001–130 are merged on substrate `pass6`, install local substrate, then build cards 221–228 in order on substrate-ui `pass6`.

**Deck lines naming this group.** Other pass-6 decks do not assign files to substrate-ui; substrate-ui is only in `CHUNKS.md` and this deck.

## G0 coverage

| File | Card | Change |
| --- | --- | --- |
| `backend/applications/one_shot_runs.py` | 221 | none |
| `topologies/session/build_and_review_runs/run_table.py` | 222 | none |
| `topologies/session/turn_execution/dispatcher.py` | 223 | none |
| `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` | 224 | none |
| `tests/topologies/session/session_inputs/test_interrupt_pending.py` | 225 | none |
| `tests/topologies/session/test_interrupt_end_to_end.py` | 226 | none |
| `tests/topologies/session/test_reply_and_return.py` | 227 | none |
| `tests/topologies/session/test_session_topology_failure_modes.py` | 228 | none |

## Card table

| # | slug | kind | file | prereq |
| --- | --- | --- | --- | --- |
| 221 | one-shot-runs-keeps-held-runtime-run | verify | `backend/applications/one_shot_runs.py` | substrate 001–130 built; install script |
| 222 | run-table-keeps-held-runtime-run | verify | `topologies/session/build_and_review_runs/run_table.py` | same |
| 223 | dispatcher-keeps-run-and-resume-with | verify | `topologies/session/turn_execution/dispatcher.py` | same |
| 224 | prompt-fragment-interrupt-test-unchanged | verify | `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` | same |
| 225 | interrupt-pending-test-unchanged | verify | `tests/topologies/session/session_inputs/test_interrupt_pending.py` | same |
| 226 | interrupt-e2e-test-unchanged | verify | `tests/topologies/session/test_interrupt_end_to_end.py` | same |
| 227 | reply-and-return-test-unchanged | verify | `tests/topologies/session/test_reply_and_return.py` | same |
| 228 | session-failure-modes-test-unchanged | verify | `tests/topologies/session/test_session_topology_failure_modes.py` | same |

Cards 229–250: unused (S2).

## Gaps

None. T0, the plan pass-6 bullet on `Runtime.run`, and `FORM-substrate-ui.md` fix the held-`Runtime` exception; no writer choice.

## S4 — overflow card 265, coverage R2

`.importlinter` is not on `CHUNKS.md` and not among the eight held-`Runtime.run` files. Coverage found four lines that name modules src 017 and 023 delete. Cards 221–228 do not stop; the names would remain in the app contracts.

### S4 inventory

Tree: substrate-ui `f188eacc`.

```text
git grep -nE 'substrate\.(runtime|topology\.definition)' -- .importlinter
```

Lines 56–57 (`public-names-only`) and 75, 77 (`session-below-daemon`).

### S4 card table

| # | slug | kind | file | prereq |
| --- | --- | --- | --- | --- |
| 265 | ui-importlinter-drops-deleted-modules | finish | `.importlinter` | substrate 266 and 023; install script |

`substrate.topology.runtime` and `substrate.topology.topology` stay forbidden.

## Probes (K3)

None.
# Deck: references, cards 221–263

The group is the three reference topologies of the product spec, the new forms of the three examples substrate-ui also uses, and the walkthroughs. The cards are written against `14874fa1`. Cards 264–280 are unused.

The earlier cards this group builds on are 001, 006, 008, 010, 014, 016 and 018 of shared, and 101 of conversations, whose `recorded` the tests read their records with. None of them changes a file that a card here changes.

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. Each example is a folder of `examples/` with its own `__main__.py` and flags, run as `python -m examples.<name>`.
2. Each topology is a named class with its own typed parameters, built on the forms of pass 3.
3. Prompts are template files beside the topology.
4. A Producer's input is a frozen Struct; no `Any`, no positional boolean, no flag that switches a model for a stand-in.
5. Each example has a committed CI record that a fresh run matches.
6. Each example that calls a model has a test marked `realmodel`, which reads its claim from the record.
7. The old modules `best_of_n_verified`, `fanout_review` and `research_sweep` stay until pass 5. They do not change, but for the faults F6 and F7 in `fanout_review`, which direction 29 has mended in this pass.
8. The records of `docs/walkthroughs/records/` move to the examples, and `scripts/gen_walkthrough_records.py` goes.

## Searches

Run from the root of substrate at `14874fa1`. `OLD` is `src/substrate/examples/spec_references src/substrate/examples/best_of_n_verified.py src/substrate/examples/fanout_review.py src/substrate/examples/research_sweep.py`.

### S1. Deprecated forms

`git grep -nE 'Runtime\(|external=|Embedded|as_fragment|best_of_n_fragment|KindBuffer|BufferView|\.definition|runtime\.execution' 14874fa1 -- OLD scripts/gen_walkthrough_records.py`

```
scripts/gen_walkthrough_records.py      21, 41, 55, 56, 64           Runtime
best_of_n_verified.py                   13, 118                      best_of_n_fragment
fanout_review.py                        96                           as_fragment
research_sweep.py                       17, 67                       KindBuffer
spec_references/codesynth.py            17, 18, 19, 21, 22, 111, 158, 167   BufferView, Embedded, old paths
spec_references/ensemble.py             15, 16, 18                   old paths
spec_references/pipeline.py             16, 18, 219                  old paths, external=
spec_references/walkthrough.py          30, 77, 108, 133, 162        Runtime
```

### S2. Inputs read from a dict, and `Any`

`grep -cE '\bAny\b|\.get\(|hasattr'` on each file of `OLD`, the number of lines:

```
best_of_n_verified.py                   12
fanout_review.py                        4
research_sweep.py                       25
spec_references/codesynth.py            16
spec_references/ensemble.py             0
spec_references/pipeline.py             25
spec_references/walkthrough.py          3
```

`git grep -E` finds fewer, because it does not read `\b` as a word boundary on this machine.

### S3. Prompts written in code

`git grep -nE 'prompt ?=|system=' 14874fa1 -- OLD`

```
best_of_n_verified.py                   47–50, 57–63, 79             drafter, verifier
research_sweep.py                       98, 122, 145                 reader, critic, synthesizer
spec_references/ensemble.py             48, 60–63                    the question itself, adjudicator
spec_references/pipeline.py             99                           the row itself
spec_references/walkthrough.py          49, 58, 65, 97, 151, 156     five system prompts, the writer
```

### S4. Functions that return a Topology

`git grep -nE '^(def .*_topology|class )' 14874fa1 -- OLD`: `best_of_n_verified_topology`, `fanout_review_topology`, `research_sweep_topology`, `codesynth_inner_topology`, `codesynth_composed_topology`, `ensemble_topology`, `pipeline_topology`.

### S5. Who names these modules, the records and the script

`git grep -lE 'examples[./](spec_references|best_of_n_verified|fanout_review|research_sweep)' 14874fa1 -- ':!process'`, and `git grep -nE 'spec_references|docs/walkthroughs|gen_walkthrough|reference\.walkthrough|codesynth' -- ':!process'`:

```
CONTRIBUTING.md:53                      the records and the script
demo.sh:9,15                            the records
docs/demo.md:34–174,255                 the records, seven lines, and the page
docs/design/substrate-as-a-tool.md:44,47
docs/tool-loop/tool-loop-futures.md:88
docs/adding-a-topology.md:164           walkthrough.py
README.md:124, docs/tutorial.md:243     the page, whose path stays
src/substrate/examples/README.md, __init__.py
tests/examples/spec_references/test_reference_topologies.py
tests/examples/test_real_model_demos.py:14–16
tests/test_installed_public_examples.py:61
```

In substrate-ui: `scripts/baselines/names.json:569,570` and `private_imports.json:25`, and the users of the three modules that stay.

### Found by reading

Faults in the old code. A fault is mended in the pass that finds it (direction 29), and the new form is where this pass writes.

| # | Fault | How it was seen | Card |
| --- | --- | --- | --- |
| F1 | the pipeline's retry is handed the refused junk as the row's text | ran the old pipeline; the second input of row 1 is `<<invalid>>` | 229, test 231 |
| F2 | the pipeline pauses at the first `RetryExhausted` and cancels the rows still at work | ran it with a Responder that takes 0.2 seconds; no row was transformed | 229, test 231 |
| F3 | a declaration is checked when its body has only begun, so half a line is parsed | read `_complete_defs`; `def add(a, b):\n    return a + ` counts as complete | 235, test 238 |
| F4 | a chunk that completes two declarations announces one | read the Trigger, which takes `[-1]` | 235, test 238 |
| F5 | the artifact is ready at the first declaration that passes and always counts one | read the Trigger; the committed `r3-inner` says `"declarations": 1` for two | 235, test 238 |
| F6 | a new file is left out of a review when its name holds a space, or a character that git quotes, such as a letter outside ASCII | read `changed_files`, which splits git's list at spaces, and ran it over nine names; it found three | new form: 251, test 252; old module: 263 with its test |
| F7 | a file that is not UTF-8 ends a review with a `UnicodeDecodeError` | the review of the cards ran it on a file in Latin-1 | new form: 251, test 252; old module: 263 with its test |

Also: `fanout_review_topology` runs git while the Topology is built (rule 18, card 251). `test_pipeline_cascade_halt_and_resume` is marked `realmodel` and calls no model (card 233). Four of the six examples had no live test in this repository: the pipeline, best-of-N verified, the fan-out review and the research sweep.

## Instances and cards

| Instance | Cards |
| --- | --- |
| `spec_references/ensemble.py`, `ensemble_topology` | 222, 223 |
| `_gen_r1`, the record `r1` | 224 |
| the two `r1` tests | 225 |
| `_run_r1` of `walkthrough.py` | 226, 227 |
| `test_ensemble_real_disagreement_and_cancel` | 227 |
| `spec_references/pipeline.py`, `pipeline_topology`, `operator_override` | 229 |
| `_gen_r2`, the record `r2` | 230 |
| the `r2` test; `test_pipeline_cascade_halt_and_resume` | 231 |
| `_run_r2` | 228, 232, 233 |
| `spec_references/codesynth.py`, the inner and the outer topology | 234, 235, 236 |
| `_gen_r3`, the records `r3` and `r3-inner` | 237 |
| the `r3` test | 238 |
| `_run_r3` | 239, 240 |
| `test_codesynth_concurrent_checker_isolation` | 240 |
| the new form of `best_of_n_verified` | 241–247 |
| the new form of `fanout_review` | 248–252 |
| the new form of `research_sweep` | 253–259 |
| `docs/walkthroughs/README.md` | 260 |
| `tests/examples/spec_references/test_reference_topologies.py` | 261 |
| `docs/walkthroughs/records/`, `scripts/gen_walkthrough_records.py` | 262 |
| `changed_files` of the old `fanout_review.py`, the faults F6 and F7 | 263 |

No card changes `spec_references/`, which the closing group removes. Of the three modules that stay until pass 5, card 263 changes the three calls to git in `fanout_review.py` and adds an import; `best_of_n_verified.py` and `research_sweep.py` do not change.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 221 | a-stand-in-model-echoes-its-prompt | add | `tests/support/echoing_model.py` | none |
| 222 | the-prompts-of-the-ensemble-are-files | add | two templates | 008 |
| 223 | the-ensemble-is-a-named-topology | add | `topology.py`, `__init__.py` | 222 |
| 224 | the-ensemble-has-its-record | add | `ci_configuration.py`, its record | 014, 223 |
| 225 | the-ensemble-is-tested-by-its-record | add | `test_ensemble.py` | 101, 224 |
| 226 | the-ensemble-runs-with-python-m | add | `command_line.py`, `__main__.py` | 006, 008, 010, 224 |
| 227 | the-ensemble-is-run-by-its-command-and-by-a-model | add | `test_command_line.py`, `test_real_model.py` | 016, 101, 226 |
| 228 | the-system-prompt-of-the-pipeline-is-a-file | add | one template | none |
| 229 | the-pipeline-is-a-named-topology | add | `topology.py`, `__init__.py` | 006 |
| 230 | the-pipeline-has-its-record | add | `ci_configuration.py`, its record | 014, 229 |
| 231 | the-pipeline-is-tested-by-its-record | add | `test_pipeline.py` | 101, 221, 230 |
| 232 | the-pipeline-runs-and-resumes-with-python-m | add | `command_line.py`, `__main__.py` | 006, 008, 010, 228, 230 |
| 233 | the-pipeline-is-run-by-its-command-and-by-a-model | add | two tests | 016, 101, 232 |
| 234 | the-prompts-of-code-synthesis-are-files | add | two templates | 008 |
| 235 | code-is-checked-while-it-is-written | add | `writing.py`, `__init__.py` | 006, 234 |
| 236 | code-synthesis-runs-the-writing-inside-a-producer | add | `topology.py`, `__init__.py` | 235 |
| 237 | code-synthesis-has-its-two-records | add | `ci_configuration.py`, its two records | 014, 236 |
| 238 | code-synthesis-is-tested-by-its-two-records | add | `test_code_synthesis.py` | 101, 237 |
| 239 | code-synthesis-runs-with-python-m | add | `command_line.py`, `__main__.py` | 006, 008, 010, 237 |
| 240 | code-synthesis-is-run-by-its-command-and-by-a-model | add | two tests | 016, 101, 239 |
| 241 | the-prompts-of-best-of-n-verified-are-files | add | two templates | 008 |
| 242 | a-candidate-is-verified-by-a-check-or-by-a-model | add | `verification.py`, `__init__.py` | 001, 241 |
| 243 | best-of-n-verified-is-a-named-topology | add | `topology.py`, `__init__.py` | 242 |
| 244 | best-of-n-verified-has-its-record | add | `ci_configuration.py`, its record | 014, 243 |
| 245 | best-of-n-verified-is-tested | add | `test_verification.py`, `test_best_of_n_verified.py` | 101, 221, 243 |
| 246 | best-of-n-verified-runs-with-python-m | add | `command_line.py`, `__main__.py` | 006, 008, 010, 244 |
| 247 | best-of-n-verified-is-run-by-its-command-and-by-a-model | add | two tests | 016, 101, 246 |
| 248 | the-fanout-review-is-a-named-topology | add | `topology.py`, `__init__.py` | 006 |
| 249 | the-fanout-review-has-its-record | add | `ci_configuration.py`, its record | 014, 248 |
| 250 | the-fanout-review-is-tested-by-its-record | add | `test_fanout_review.py` | 018, 101, 249 |
| 251 | the-fanout-review-runs-with-python-m | add | `command_line.py`, `__main__.py` | 006, 010, 249 |
| 252 | the-fanout-review-is-run-by-its-command-and-by-a-model | add | two tests | 016, 101, 251 |
| 253 | the-reader-and-its-findings-have-templates | add | two templates | 008 |
| 254 | the-critic-and-the-synthesizer-have-templates | add | two templates | 008, 253 |
| 255 | the-research-sweep-is-a-named-topology | add | `topology.py`, `__init__.py` | 001, 253, 254 |
| 256 | the-research-sweep-has-its-record | add | `ci_configuration.py`, its record | 014, 255 |
| 257 | the-research-sweep-is-tested-by-its-record | add | `test_research_sweep.py` | 101, 221, 255 |
| 258 | the-research-sweep-runs-with-python-m | add | `command_line.py`, `__main__.py` | 006, 008, 010, 256 |
| 259 | the-research-sweep-is-run-by-its-command-and-by-a-model | add | two tests | 016, 101, 258 |
| 260 | the-walkthroughs-run-the-examples | docs | `docs/walkthroughs/README.md` | 224, 226, 230, 232, 237, 239 |
| 261 | the-old-test-of-the-reference-topologies-goes | remove | `test_reference_topologies.py` | 225, 231, 238 |
| 262 | the-old-walkthrough-records-and-their-script-go | remove | `docs/walkthroughs/records/`, `scripts/gen_walkthrough_records.py` | 224, 230, 237, 260, 336, 341, 342, 343 |
| 263 | the-old-fanout-review-finds-every-new-file | finish | `src/substrate/examples/fanout_review.py`, `test_old_fanout_review_module.py` | none |

A record is written by a program, from the file of the same card, so it stands beside that file and is not counted as a file the builder edits.

After 101 and 221 the six examples do not touch each other. Their chains, 222–227, 228–233, 234–240, 241–247, 248–252 and 253–259, may be built side by side.

## Modules cut from a `topology.py`

The form asks the deck to name them.

| Module | What it holds | Why it stands alone |
| --- | --- | --- |
| `examples/code_synthesis/writing.py` | `CheckedWriting`, the Topology of the inner run, with its events | how code is written and checked can change without the run around it |
| `examples/best_of_n_verified/verification.py` | the two ways to verify a candidate | how a candidate is verified can change without the loop |

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| The flags of each example | ensemble: `--question`, `--quorum`, `--linger`; pipeline: `--rows`, `--override`; code synthesis: `--task`; best-of-N verified: `--task`, `--candidates`, `--rounds`; fan-out review: `--repository`, `--ref`, `--quorum`; research sweep: the paths and `--question` | the parameters of the old functions that a person would change; plan, "its own flags: model, rounds, topic" |
| One `--model` where the old walkthrough used two | the model takes every part; the class still takes a Responder for each | the plan's single flag `model` |
| How the pipeline is resumed from the command line | a second command with `--override ROW` on the same `--root` | product spec, section 8: a "human-input event resumes the run"; the run is persistent, so the resumption is a process of its own |
| When the pipeline pauses | when only the operator can go on (F2) | direction 29; technical fact: a run that pauses cancels what is running (`topology/runtime.py`, `cancel_all`) |
| Which row `--override` takes | one that the paused run in `--root` escalated; the record is read first | rule 19 |
| When a declaration is whole | when the next statement at the top level begins, or the writing ends, which the last chunk says; Python's tokenizer tells where a statement begins | direction 29; the language reference, "Lexical analysis": inside brackets and triple-quoted strings a line at the margin begins nothing, and a comment is no statement |
| The size of a chunk | ten characters, so that at the default task a function is checked while the next is written | product spec, section 8: the topology exercises "overlap" |
| How a live test knows that the named model answered | each answer is preceded by its `ModelUsage`, now also in the ensemble, the pipeline and code synthesis | best-of-N, the code review and the research sweep record it already |
| A quorum over the number of members | refused by `Ensemble`; `FanoutReview` cuts its own to the number of roles, as today | rule 19; the old `fanout_review_topology` |
| `slow_roles` and `linger_seconds` of the fan-out review | left out | plan, pass 4: "Code there that nothing calls is used or deleted" |
| When the artifact is ready | when the code is whole and every declaration has passed | direction 29; product spec: it exports "only `ArtifactReady`" |
| Where the writer's model is asked | in the Producer that writes; the old walkthrough asked it before the run | `CHUNKS.md`: the class is handed Responders; the answer is then on the record |
| The name of the event `TypecheckOk` | `DeclarationChecked`, with `is_valid` | rule 17: it was emitted also when the check failed, and checks no types |
| The parameter for the inner record | `inner_record: Path`, its whole place | `DECK-shared.md` leaves it to this group; rule 16 |
| How two ways to verify are one parameter | a function of the task that gives a body, made by `verify_by_check` or `verify_by_model`; the class hands it its own task | rule 13, Strategy; rule 16 |
| Where git and the files are read | `command_line.py` of the example | the form: "Files, programs and the choice of a model stay at the edge" |
| What the fan-out review's CI run reviews | a diff written down | `CHUNKS.md`: a configuration that a fresh run can match |
| Whether the fan-out review has `templates/` | it has none; its prompts are those of `code_review_topology` | `CHUNKS.md`: a ready-made topology is included as it is until pass 5 |
| The adjudicator's second instruction, a system prompt | left out; the prompt says the same | rule 16 |
| What the walkthrough page becomes | the commands and what to look for in each record; the transcripts go | rule 11; the transcripts are the printed lines of the old walkthrough, whose place the commands take |
| How a test sees what a model was asked | `Echoes`, a stand-in that answers with its prompt | rule 21 |
| When the old records go | in the last card, after the closing group's documents stop naming them | checklist B3, "remove: deletes an old place once nothing imports it" |

Every module's place is fixed by the form. No card puts one elsewhere.

## Cross-package

A file outside the group's list that a card creates: `tests/support/echoing_model.py` (card 221).

For the closing group:

- `CONTRIBUTING.md`, `demo.sh`, `docs/demo.md`, `docs/design/substrate-as-a-tool.md` and `docs/tool-loop/tool-loop-futures.md` name the old records. The new ones are `examples/ensemble/records/ci_mode.record` for `r1`, `examples/pipeline/records/ci_mode.record` for `r2`, and `examples/code_synthesis/records/ci_mode.record` and `ci_mode_inner.record` for `r3` and `r3-inner`. Card 262 waits for these five.
- `demo.sh` asks for the Producer `artifact[01KV1VGAYWVBTJ35V5Q54W7A72]` by its instance. In the new inner record it is `publish`, with an id that the record gives.
- `docs/demo.md` quotes lines of the old records; the kinds, the ids and the positions differ in the new ones.
- `docs/adding-a-topology.md:164` names `walkthrough.py`; the commands of `docs/walkthroughs/README.md` take its place.
- `README.md:124` calls the page "Worked topologies with real-model transcripts"; after card 260 it has commands and no transcripts.
- Of `test_real_model_demos.py`, the tests of the ensemble, the pipeline and code synthesis are in 227, 231, 233 and 240.
- `tests/test_installed_public_examples.py:61` names `spec_references.walkthrough`.
- `process/WORKING_AGREEMENT.md`: the six examples need their rows.
- `tests/examples/fanout_review/test_old_fanout_review_module.py` (card 263) imports the old module, so it stays through the closing group and goes with that module in pass 5.

For the build order: cards 221–261 after shared and after card 101; card 262 after 336, 341, 342 and 343 of closing; card 263 at any time.

## Probes

Each on files typed for it in the scratchpad (K3).

- The old ensemble, six runs with the configuration of `r1`: no divergence between any two.
- The old pipeline with a Responder that waits 0.2 seconds, and with the stand-in: F1 and F2 above.
- A Topology of five small Producers: a pause that asks for `context.quiescent`, the resumption through an `input_producer`, a View that folds into a `Counter`, and the ids of Triggers with a named rule and with its inverse.
- Two small Producers, with and without `asyncio.sleep(0)` between events: "A A A A B B B B" without it and an interleaved order with it, four runs of four alike.
- The old `changed_files`, and git's two calls with `-z`, over nine names of new files from a folder outside the repository: three found, and nine.
- What `tokenize` yields and raises for twelve texts that are cut short or are not Python.
- The layout of five templates under the settings of `examples/prompts.py`.

The new files quoted in cards 006, 008, 010, 016, 101, 221–259 and 263 were copied out of the cards by a program into the scratchpad, where ruff's lint and format, the three codes of C8 and mypy read them; all pass. The four assertions that compare a template with the old text were run there too, and pass. The program writes to no card.

After the review the files of these cards, of 018 and of the record scripts of 014 were run there, beside a copy of `src/`, as the team lead asked:

- the tests with stand-ins: 96 pass; the seven live tests pass;
- the records of the six examples, written once and run again twice: no divergence;
- the live tests with `--model` made to do nothing in each example: the one that runs the command fails in all six; with another Responder in the place of the named model all seven fail;
- the reading of statements in card 235 against `ast` on 59 files of the library, each in chunks of 7, 10 and 64 characters: the same declarations; and on 3,000 cut or broken texts: no error.

## Files read

Every file of the group was read in full, and `tests/examples/test_real_model_demos.py`, `src/substrate/examples/ci_configurations.py`, the two topologies that are included, and the parts of the library the cards call. In substrate-ui, read in full and not changed: the nine test files of the three modules in `tests/orchestration/applications/`, and `application_ci_topologies.py` there.

Read in part, for one fact each: `docs/specs/product_spec/draft8.md`, lines 750–785; `README.md`, lines 115–130; the records under `docs/walkthroughs/records/`, whose events were listed by kind for `r3-inner` and which no card quotes.

# Deck: conversations, cards 101–145

The group is the conversation engine, its instruments, its score, the four examples that configure it (`debate`, `intel_asymmetry`, `natural_conversation`, `prisoners_dilemma`), their five committed records and the seven files of `tests/examples/conversation/`. The cards are written against `14874fa1`, with cards 001–018 built. Cards 146–160 are unused. The cards were corrected after the review of 2026-12-19; 145 is the one it added.

Every new file is written beside the old one, which stays until the closing group. The seven old test files go in this group, each in or after the card that writes its successor.

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. The examples leave the package for `examples/`, one folder each, with a `__main__.py` and its own flags.
2. Each topology is a named class that hands its parts to `super().__init__`.
3. Prompts and turn templates are files, shared where shared.
4. No example uses a deprecated form: `Fragment`, `KindBuffer`, a bare callable where a `Predicate` goes, `Runtime.run`.
5. Rules 11 to 21 hold in every function and class, and no `@dataclass` is written.
6. A Producer's input is a frozen Struct. No flag switches a function between a model and a stand-in.
7. Every example has a committed CI record that a fresh run matches, and a test on a real model.
8. A test moves with its example, and no behavior it checked is lost.

## Searches

From the root of substrate at `14874fa1`. `OLD` is `src/substrate/examples/conversation` and the four modules `debate.py`, `intel_asymmetry.py`, `natural_conversation.py` and `prisoners_dilemma.py`, 13 files by `git ls-files`.

### S1. The codes

`ruff check --isolated --line-length 100 --target-version py312 --select <every code of python-form.md, "Tooling">` over `OLD`: four findings, all `ANN401` on the parameter `inp`: `engine.py:122`, `instruments/common_ground.py:23`, `instruments/grader.py:26`, `instruments/repair.py:29`. Over the old tests it finds only `INP001`, which does not apply to tests.

### S2. Old forms and untyped input

`git grep -nE 'Fragment|KindBuffer|@dataclass|walkthrough|hasattr\(|\.get\(|except Exception|_ = await'` over `OLD`:

```
conversation/engine.py:18,47                     KindBuffer
conversation/engine.py:24,85,95,161              Fragment
conversation/engine.py:56,58                     walkthrough
conversation/engine.py:123–126,131,132           a dict read with get
conversation/instruments/common_ground.py:24–26  a dict read with get; an answer thrown away
conversation/instruments/grader.py:27,28,31      the same
conversation/instruments/repair.py:30,31         the same
conversation/instruments/scoring.py:15,25,43,52,63   @dataclass
conversation/score.py:41,46                      except Exception
debate.py:35,37,38                               walkthrough
intel_asymmetry.py:73,77,84                      walkthrough
natural_conversation.py:11,47                    Fragment
natural_conversation.py:81,86,87,89              walkthrough
prisoners_dilemma.py:48,52,59                    walkthrough
```

### S3. Prompts written in code

`git grep -nE '^_[A-Z_]+(_SYS|_RULES|_PAYOFF|_Q|_THIN|_TOPIC|_CLAIM) =|user_msg = '` over `OLD`:

```
conversation/engine.py:134,140
debate.py:10,12,18,26
intel_asymmetry.py:45,49,56,63
natural_conversation.py:34,39
prisoners_dilemma.py:32,36,41
```

### S4. Users

`git grep -lE 'examples[./](conversation|debate|intel_asymmetry|natural_conversation|prisoners_dilemma)|(debate|intel_asymmetry|natural_conversation|prisoners_dilemma)_topology'` outside `process/`. Outside the group: `docs/application-catalogue.md`, `docs/design/ui-design-handoff.md`, `src/substrate/examples/README.md`, `src/substrate/examples/ci_configurations.py` and `tests/examples/test_real_model_demos.py`. In substrate-ui: `scripts/baselines/names.json`. All six are the closing group's.

### S5. The records

`git ls-files 'src/substrate/examples/*/records'` for the group: `ci_mode.record` of `debate`, `intel_asymmetry`, `natural_conversation`, `natural_conversation_bare` and `prisoners_dilemma`.

### Found by reading

| Where | What | Rule | Card |
| --- | --- | --- | --- |
| `instruments/*.py` | each body asks a Responder and uses nothing of the answer | 11, 14 | 105–107 |
| `repair.py:26` | `ci_status` and `alternate`; one caller, always alternating | 11 | 106 |
| `grader.py:39`, `score.py:51` | the speaker and round are joined into `claim`, and the score command takes the text apart | 16 | 107, 110 |
| `scoring.py:15–32` | `Prediction` and `Outcome` carry a `claim` no rule reads | 11 | 104 |
| `scoring.py:43–71` | three classes without state | 13, 15 | 104 |
| `engine.py:69,143–145,159,203` | `converge_at`, `Converged` and the threshold that waits for it; the one caller is a test | 11 | 102, 109, 114 |
| `engine.py:158` | `max_rounds` of 0 or less lets one speaker speak once, and the run finalises | 19 | 109, and the flags in 120, 127, 134, 141 |
| `engine.py:55` | one function makes stand-ins or model adapters by a flag | 14, 18 | 145; the stand-ins in 119, 126, 133, 140 |
| `engine.py:73` | the outcome function takes a round it never reads | 11 | 109 |
| `intel_asymmetry.py:33` | a confidence of three digits held to 0 or more | 11 | 132 |
| `prisoners_dilemma.py:17`, `intel_asymmetry.py:17`, `repair.py:16` | a fixed set of words typed `str` | 16 | 106, 125, 132 |

## Instances and order

Leaves first: the events, the instruments, the engine, then the examples that configure it.

| # | Instance | Card |
| --- | --- | --- |
| 1 | `_payloads` of `test_real_model_demos.py`, needed by the tests of every example | 101 |
| 2 | `engine.py`: `Turn`, `TRANSCRIPT`; `Converged` is not written again | 102 |
| 3 | `instruments/exceptions.py` | 103 |
| 4 | `instruments/scoring.py` | 104 |
| 5 | `instruments/common_ground.py`, and its wiring in `natural_conversation.py:50–58` | 105 |
| 6 | `instruments/repair.py`, and its wiring in `natural_conversation.py:59–67` | 106 |
| 7 | `instruments/grader.py`, and its wiring in `natural_conversation.py:68–74` | 107 |
| 8 | `instruments/__init__.py` | 103–107 |
| 9 | `engine.py:127–140`, the prompts of a turn | 108 |
| 10 | `engine.py`, the rest, and `conversation/__init__.py` | 109 |
| 11 | `score.py` | 110 |
| 12 | `test_instruments_scoring.py` | 111 |
| 13 | `test_instruments_grader.py` | 112 |
| 14 | `test_conversation_declared.py` | 113 |
| 15 | `test_conversation_engine.py` | 114 |
| 16 | `test_score_command.py` | 115 |
| 17 | `debate.py`: prompts; class; stand-ins and record; flags | 116, 117; 118; 119; 120 |
| 18 | `prisoners_dilemma.py`, the same | 123, 124; 125; 126; 127 |
| 19 | `intel_asymmetry.py`, the same | 130, 131; 132; 133; 134 |
| 20 | `natural_conversation.py`, the same, with both its records | 138; 139; 140; 141 |
| 21 | `test_conversation_demos.py` | 121, 128, 135; removed in 137 |
| 22 | `test_natural_conversation_ablation.py` | 142 |
| 23 | the four tests of the group in `test_real_model_demos.py` | 122, 129, 136, 144 |
| 24 | `engine.py:55–60`, `speakers`, and `TURN_MAX_TOKENS` | 145 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 101 | tests-read-events-as-their-types | add | `tests/support/recorded_events.py` | none |
| 102 | a-conversation-has-its-events | add | `conversation/events.py`, `conversation/__init__.py` | 006 |
| 103 | the-instruments-have-their-error | add | `instruments/exceptions.py`, `instruments/__init__.py` | 102 |
| 104 | a-scoring-rule-is-a-function | add | `instruments/scoring.py`, `instruments/__init__.py` | 103 |
| 105 | the-common-ground-is-an-instrument | add | `instruments/common_ground.py`, `instruments/__init__.py` | 102, 104 |
| 106 | the-repair-cue-is-an-instrument | add | `instruments/repair.py`, `instruments/__init__.py` | 102, 105 |
| 107 | the-grader-is-an-instrument | add | `instruments/grader.py`, `instruments/__init__.py` | 102, 104, 106 |
| 108 | the-turns-have-their-templates | add | `conversation/templates/open.j2`, `next_turn.j2` | 008, 102 |
| 109 | a-conversation-is-a-topology | add | `conversation/topology.py`, `conversation/__init__.py` | 105–108 |
| 110 | the-score-of-a-record | add | `conversation/score.py` | 107, 109 |
| 111 | the-scoring-rules-are-tested | add | `test_scoring.py`; `test_instruments_scoring.py` goes | 104, 109 |
| 112 | the-grader-is-tested | add | `test_grader.py`; `test_instruments_grader.py` goes | 101, 109 |
| 113 | the-instruments-reach-the-next-speaker | add | `test_instruments.py`; `test_conversation_declared.py` goes | 018, 101, 109 |
| 114 | the-turns-are-tested | add | `test_topology.py`; `test_conversation_engine.py` goes | 018, 101, 109 |
| 115 | the-score-command-is-tested | add | `test_score.py`; `test_score_command.py` goes | 110 |
| 116 | the-debate-has-its-first-side | add | `debate/templates/rules.j2`, `pro.j2` | 108 |
| 117 | the-debate-has-its-second-side | add | `debate/templates/con.j2` | 116 |
| 118 | a-debate-is-a-topology | add | `debate/topology.py`, `debate/__init__.py` | 109, 116, 117 |
| 119 | the-debate-has-its-record | add | `debate/ci_configuration.py`, its record | 014, 118 |
| 120 | the-debate-runs-from-the-command-line | add | `debate/command_line.py`, `debate/__main__.py` | 006, 012, 119, 145 |
| 121 | the-debate-is-tested | add | `debate/test_topology.py`, `test_command_line.py` | 101, 120 |
| 122 | a-model-argues-both-sides | add | `debate/test_real_model.py` | 016, 101, 120 |
| 123 | the-dilemma-has-its-payoffs | add | `prisoners_dilemma/templates/payoffs.j2`, `alpha.j2` | 108 |
| 124 | bravo-has-a-brief | add | `prisoners_dilemma/templates/bravo.j2` | 123 |
| 125 | the-dilemma-is-a-topology | add | `prisoners_dilemma/topology.py`, `__init__.py` | 109, 123, 124 |
| 126 | the-dilemma-has-its-record | add | `prisoners_dilemma/ci_configuration.py`, its record | 014, 125 |
| 127 | the-dilemma-runs-from-the-command-line | add | `prisoners_dilemma/command_line.py`, `__main__.py` | 006, 126, 145 |
| 128 | the-dilemma-is-tested | add | `prisoners_dilemma/test_topology.py`, `test_command_line.py` | 101, 127 |
| 129 | a-model-decides-the-dilemma | add | `prisoners_dilemma/test_real_model.py` | 016, 101, 127 |
| 130 | the-analysts-share-a-question | add | `intel_asymmetry/templates/question.j2`, `rules.j2` | 108 |
| 131 | each-analyst-has-a-brief | add | `intel_asymmetry/templates/humint.j2`, `sigint.j2` | 130 |
| 132 | the-fusion-cell-is-a-topology | add | `intel_asymmetry/topology.py`, `__init__.py` | 109, 130, 131 |
| 133 | the-fusion-cell-has-its-record | add | `intel_asymmetry/ci_configuration.py`, its record | 014, 132 |
| 134 | the-fusion-cell-runs-from-the-command-line | add | `intel_asymmetry/command_line.py`, `__main__.py` | 006, 133, 145 |
| 135 | the-fusion-cell-is-tested | add | `intel_asymmetry/test_topology.py`, `test_command_line.py` | 101, 134 |
| 136 | a-model-makes-the-calls | add | `intel_asymmetry/test_real_model.py` | 016, 101, 134 |
| 137 | the-old-demo-tests-go | remove | `test_conversation_demos.py` | 121, 128, 135 |
| 138 | the-natural-conversation-has-a-brief | add | `natural_conversation/templates/speaker.j2` | 108 |
| 139 | the-natural-conversation-is-a-topology | add | `natural_conversation/topology.py`, `__init__.py` | 109, 138 |
| 140 | the-natural-conversation-has-its-records | add | `natural_conversation/ci_configuration.py`, its two records | 014, 139 |
| 141 | the-natural-conversation-runs-from-the-command-line | add | `natural_conversation/command_line.py`, `__main__.py` | 006, 110, 140, 145 |
| 142 | what-the-instruments-change-is-tested | add | `natural_conversation/test_topology.py`; `test_natural_conversation_ablation.py` goes | 101, 140 |
| 143 | the-flags-of-the-natural-conversation-are-tested | add | `natural_conversation/test_command_line.py` | 101, 141 |
| 144 | a-model-converses-with-and-without-instruments | add | `natural_conversation/test_real_model.py` | 016, 101, 141 |
| 145 | one-choice-of-who-speaks | add | `conversation/responders.py`, `conversation/test_responders.py` | 010, 109 |

A record is written by the record script and is counted as one file, as `uv.lock` is in cards 004 and 005. `instruments/__init__.py` changes in five cards, one name at a time, as `examples/__init__.py` does in cards 006, 008 and 010. Each card quotes it as the one before leaves it.

The build order is 101 to 115, then 145, then 116 to 144. Card 145 is needed by 120, 127, 134 and 141.

After card 145 the four examples touch no file in common. Cards 116–122, 123–129, 130–136 and 138–144 can be built side by side (E2); card 137 waits for the first three.

`tests/test_structure.py` does not read `examples/` until a card of the closing group, so no card here names it. The commit hook runs it all the same.

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| How an instrument is written without `Fragment` | a named Topology without an `initial`: `CommonGroundKeeper`, `RepairDetector`, `Grader` | the plan, "Topologies composing with Topologies", and comment 31; `CHUNKS.md`, `includes=` |
| In what order the included parts answer a Turn | the turn-taking is an included part too, after the instruments | `includes` appends in order; a probe showed that this keeps the order the old engine has |
| Where `TRANSCRIPT` is | `conversation/events.py` | rule 11; the form says the instruments read that module, and in `topology.py` it would make a cycle |
| Where an example's system prompt is rendered, and how it reaches the model | the class renders it and sends it in `ModelRequest.system` | rule 14: `--topic` reaches a stand-in as well as a model, so it is never a flag the example ignores; the adapter sends the same two messages either way |
| The instruments' Responder | none | rules 11 and 14: no answer was ever used |
| What becomes of `converge_at`, which only a test calls | it goes, with `Converged`, its termination and that test | the plan, "Code there that nothing calls is used or deleted"; it governs C12, which keeps tests of behavior that stays |
| Where the choice between the stand-ins and a model is made | `speaker_responders` in `conversation/responders.py`, reached by its path and not from the face, so that no `topology.py` loads the model adapter | the form; rules 12 and 18 |
| What a conversation of no rounds does | `Conversation` refuses it with `RegistrationError`, and `main()` tells it through `parser.error` | rule 19; cards 246 and 299 do the same |
| The fields of `Grade` | `speaker` in the place of `claim` | rule 16 |
| The form of the scoring rules | an Enum and a table of functions | rule 13, whose example is this one |
| How `natural_conversation` runs without instruments | the caller hands over `INSTRUMENTS` or nothing; the flag is `--bare` | rule 14, "Remove Flag Argument"; the form names the record `bare.record` |
| The flags of each example | `--rounds` in all four; `--topic` in `debate` and `natural_conversation` | the plan names model, rounds and topic. The dilemma's payoffs and the analysts' private evidence belong to one question, so a topic would contradict the prompt |
| The flags and exit code of `score` | argparse, and 2 for a refusal | the plan's one parser for every example; argparse documentation, `ArgumentParser.error` |
| How a speaker's determinism is known | the caller states `deterministic`, which is recorded and read by replay Level 3a | rule 14: it names a fact of the Responders and switches nothing |
| Where the stand-ins and the prompt environment of an example are | constants of its `ci_configuration.py`, which `command_line.py` and the tests import | rule 16; `DECK-shared.md`, "`examples/responders.py`" |
| How the tests of every example read events | `recorded(root, event_type)` in `tests/support/recorded_events.py`, which gives an example's events and the lifecycle events as their types | rules 7, 12 and 16; `recorded_kind` of `substrate.event.kinds` |

Every module's place is fixed by the form. No card puts one elsewhere.

## What changes in the records

Each of the five records is made again, by design (C9):

- The input of a speaker is the Struct `TurnRequest`; it was a dict with `speaker_id` and `prior_turns`.
- The View is `kind-buffer-turn`; it was `transcript`. The Triggers stand in the order of the speakers.
- The stand-ins' answers differ, because they are drawn from the whole prompt and the system prompt is now in it. The choices in the dilemma and the analysts' calls may differ with them.
- A speaker declares no `Converged`, and the termination is `quiescence` alone.
- The recorded name of a speaker's body is `_turn_body.<locals>.speaker`; it was `_speaker_factory.<locals>.speaker`.
- The schemas of `Decision`, `JointCall` and `Repair` name their fixed words as an Enum.
- With the instruments: their Producers are `keep-common-ground`, `detect-misalignment` and `grade-turn`, pinned before to `common-ground`, `repair` and `grader`; a Slot holds the event itself; a `Grade` has `speaker`.

The prompts did not change: all eight system prompts and the prompts of a turn render to the old text (see Probes).

## Cross-package

For the closing group:

- The old files it removes: the 13 of `OLD` and the five records. Cards 118, 125, 132 and 139 import the old modules in one assertion each, so they are built before the removal.
- `tests/examples/test_real_model_demos.py`: `test_debate_progresses_without_echo` is card 122, `test_pd_real_decision_on_record` 129, `test_intel_real_jointcall_on_record` 136, `test_instrument_ablation_delta` 144.
- `docs/application-catalogue.md:28–29` names the two records of `natural_conversation`, now `examples/natural_conversation/records/ci_mode.record` and `bare.record`. `docs/design/ui-design-handoff.md:409` names the score command, now `python -m examples.conversation.score RECORD`.
- `process/WORKING_AGREEMENT.md:169–172` gives the homes of the engine, the instruments, the score and the four examples.
- `../substrate-ui/scripts/baselines/names.json:565,566,600` names `engine.py`, `grader.py` and `test_score_command.py`. The last goes in card 115, before the closing group runs.
- `examples/__init__.py` does not list this group's five folders; the closing group adds them.

The four real-model tests import `require_models` from `tests/support/ollama_models.py`, which card 016 of `shared` creates.

Files outside the group that a card creates: `tests/support/recorded_events.py`, card 101. Its function is for the tests of every example, and the loops, references and no-model groups import it:

```python
def recorded[E: msgspec.Struct](root: Path, event_type: type[E]) -> list[E]
```

`recorded(root, ProducerStarted)` reads lifecycle events as `recorded(root, Turn)` reads an example's own. A card that uses it lists 101 as a prerequisite, so 101 is built before all four groups. It has no prerequisite itself.

## Probes

Each in the scratchpad, outside any copy of the tree (K3).

- A small Topology typed for the purpose: the Triggers of an included Topology answer in the order of `includes`; a Struct staged by a Route reaches the next input typed; a body's nested function gives the kind `speaker-1`.
- A typed template: what `{% if %}` with `+%}` does to the newline after it.
- After the review, cards 006–012, 014, 016, 018 and 101–145 were carried out in build order on a full copy of the commit, with its own index and environment:
  - Each card's own commands, on the files as that card leaves them: 223 ran, 223 exit 0. The old test files were really removed, and the record steps ran where the cards now put them.
  - mypy, ruff, its format, the three codes over `examples/`, `lint-imports` and `strip_comments.py --check` over the whole copy: exit 0.
  - `diff_regenerated_records.py` over all 16 topologies, twice: no difference.
  - `pytest tests/examples tests/test_structure.py -m "not realmodel"`: 397 passed.
  - The four live tests on `qwen2.5:7b-instruct` and `llama3.2:1b`: 4 passed in 30 s.
  - On a second copy, with `--model` ignored the four live tests fail, each at the line that asks whether a stand-in spoke, and so does the second test of card 145. With the cut to 40 characters taken out one test of card 113 fails. With the check of the rounds taken out six cases fail.
- The templates of the cards against the constants of the old modules: the eight system prompts and the four forms of a turn's prompt are equal, character for character.

Not run: `uv run --locked` itself, for which an environment of the same packages stood in; the commit hook as a whole; and the full suite outside `tests/examples`.

## Files read

Every file of the group was read in full, the records but for one, whose first 60 frames were read; the record script writes the new ones and no card quotes them. `tests/examples/test_real_model_demos.py`, `ci_configurations.py` and the tests that span the examples were read in full. Of `docs/application-catalogue.md`, `docs/design/ui-design-handoff.md` and `process/WORKING_AGREEMENT.md`, only the lines named above were read.

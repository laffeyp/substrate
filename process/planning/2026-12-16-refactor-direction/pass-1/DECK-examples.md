# Deck: `examples` (cards 141–165; 166–170 unused)

The 32 files of the group in `CHUNKS.md`, read at `049546fe`. 25 cards; 29 of the 32 files change; 3 meet the form.

## What pass 1 asks of these files

From the plan, pass 1, and the form: package faces, errors modules, names imported from the home the form gives, imports at the module top, one plain opening sentence without history, no empty file.

## Files

| File (under `src/substrate/examples/` unless given) | Card, or the check that shows it meets the form |
| --- | --- |
| `__init__.py` | 162 |
| `adversarial_pair.py` | 149 |
| `best_of_n_verified.py` | meets the form |
| `ci_configurations.py` | 154 |
| `code_evolution.py` | 150 |
| `conversation/__init__.py` | 144 |
| `conversation/engine.py` | 143 |
| `conversation/instruments/__init__.py` | 142 |
| `conversation/instruments/common_ground.py` | 163 |
| `conversation/instruments/grader.py` | 163 |
| `conversation/instruments/repair.py` | 164 |
| `conversation/instruments/scoring.py` | 141, which creates `conversation/instruments/exceptions.py` |
| `conversation/score.py` | 145 |
| `debate.py` | 146 |
| `fanout_review.py` | 165 |
| `game_of_life.py` | 151 |
| `intel_asymmetry.py` | 147 |
| `manifests/best_of_n_verified.bundle/per-turn.md` | 161 (removed) |
| `manifests/code_review.bundle/per-turn.md` | meets the form: 51 bytes, not empty |
| `manifests/research_sweep.bundle/per-turn.md` | 161 (removed) |
| `natural_conversation.py` | 165 |
| `pair_coding.py` | 152 |
| `prisoners_dilemma.py` | 148 |
| `recursive_decomposition.py` | 153 |
| `research_sweep.py` | meets the form |
| `spec_references/__init__.py` | 159 |
| `spec_references/codesynth.py` | 155 |
| `spec_references/ensemble.py` | 156 |
| `spec_references/pipeline.py` | 157 |
| `spec_references/walkthrough.py` | 158 |
| `tool_loop/calculator.py` | 160, which also creates `tool_loop/__init__.py` and so clears `INP001` |
| `tests/test_installed_public_examples.py` | 161 |

"Meets the form" for a module means: it passes `pytest tests/test_structure.py --runxfail -k <path>` and `ruff check --config ruff-form.toml <path>` today, its docstring opens with a sentence that its code bears out, the form's docstring list does not name it, and it imports nothing from `_support` and no error class. Two modules do: `best_of_n_verified.py` and `research_sweep.py`.

## Cards

| Card | Files | Kind | Prerequisites |
| --- | --- | --- | --- |
| 141 | `conversation/instruments/exceptions.py` (new), `conversation/instruments/scoring.py` | finish | none |
| 142 | `conversation/instruments/__init__.py` | finish | 141 |
| 143 | `conversation/engine.py` | finish | 028, 031 |
| 144 | `conversation/__init__.py` | finish | 143 |
| 145 | `conversation/score.py` | finish | none |
| 146 | `debate.py` | finish | none |
| 147 | `intel_asymmetry.py` | finish | none |
| 148 | `prisoners_dilemma.py` | finish | none |
| 149 | `adversarial_pair.py` | finish | none |
| 150 | `code_evolution.py` | finish | none |
| 151 | `game_of_life.py` | finish | 028 |
| 152 | `pair_coding.py` | finish | 028 |
| 153 | `recursive_decomposition.py` | finish | none |
| 154 | `ci_configurations.py` | finish | none |
| 155 | `spec_references/codesynth.py` | finish | 028 |
| 156 | `spec_references/ensemble.py` | finish | none |
| 157 | `spec_references/pipeline.py` | finish | 001, 012, 028 |
| 158 | `spec_references/walkthrough.py` | finish | 012 |
| 159 | `spec_references/__init__.py` | finish | 155, 156, 157 |
| 160 | `tool_loop/__init__.py` (new), `tool_loop/calculator.py` | finish | none |
| 161 | two `per-turn.md` files removed, `tests/test_installed_public_examples.py` | remove | none |
| 162 | `__init__.py` | finish | 160 |
| 163 | `conversation/instruments/common_ground.py`, `conversation/instruments/grader.py` | finish | none |
| 164 | `conversation/instruments/repair.py` | finish | none |
| 165 | `natural_conversation.py`, `fanout_review.py` | finish | none |

## What each face names

By the form ("Package faces") and rule 11: the names code outside the package imports, tests aside; the types those take or return; the package's errors. Found by `git grep` in both repositories.

| Face | Names | Left out, used only in the package or its tests |
| --- | --- | --- |
| `conversation/instruments/` (142) | 11 | `REGISTRY`, `REPAIR_MISALIGNED`, the three rule classes, `Outcome`, `Prediction` |
| `conversation/` (144) | 7 | `Converged`, `TURN_MAX_TOKENS` |
| `spec_references/` (159) | 5 | 18, among them `MAX_RETRIES`, `member`, `make_adjudicator` and every event type but `OperatorOverride` |
| `tool_loop/` (160) | `calculator`, the module | all four names of `calculator.py`: only tests import them, through the module |

`REPAIR_CONTRADICTION` is used by nothing, and card 164 deletes it.

## The face of `examples/`

`examples/` is a collection of independent modules, so its `__init__.py` lists their names in `__all__` and imports none (python-form rule 5; the Python tutorial, "Importing * From a Package"; the form, "Package faces"). Card 162 writes it, after card 160 makes `tool_loop/` a subpackage.

The facts behind the rule: Python runs that file before any example, so imports at its top would load every example it names whenever one is imported. Measured by importing each module in a fresh interpreter and listing `sys.modules`:

| Example | Loads today from `substrate.models`, `topologies`, `tools`, `testing_support` |
| --- | --- |
| `game_of_life`, `spec_references.codesynth` | nothing |
| `adversarial_pair`, `pair_coding`, `recursive_decomposition`, `research_sweep`, `spec_references.ensemble`, `spec_references.pipeline` | `models.model_call` |
| `best_of_n_verified` | `models.model_call`, `topologies.best_of_n` |
| `fanout_review` | `models.model_call`, `topologies.code_review` |
| `debate`, `intel_asymmetry`, `prisoners_dilemma`, `natural_conversation` | `models.deterministic_responder`, the Ollama adapter (`models.ollama.*`) |
| `ci_configurations` | the same, through the examples it names |
| `code_evolution` | the same, with `topologies.coding_flow`, `tools.shell_tool`, `tools.background_tasks` |
| `tool_loop.calculator` | the Ollama adapter, `topologies.tool_loop`, `tools`, `testing_support.calculator` |

With such imports, `game_of_life` would load the Ollama adapter, and so would the three examples substrate-ui imports (`best_of_n_verified`, `fanout_review`, `research_sweep`). Card 162 checks in a fresh interpreter that importing `game_of_life` loads no `substrate.models` module.

## Faces that leave a module out

A module that is only run with `python -m` is a command, and the face does not name it (the form, "Package faces"). There are two here:

- `conversation/__init__.py` does not name `score.py`. Its function `score` would replace the module `conversation.score` on the package, and the four conversation examples would load `click` and `rich`.
- `spec_references/__init__.py` does not name `walkthrough.py`. It loads the Ollama adapter, which `codesynth`, `ensemble` and `pipeline` do not load today.

What the carded faces do load that was not loaded before:

- Card 144: `conversation.score` and the `conversation.instruments` modules also load `engine.py`, and with it `models.deterministic_responder` and the Ollama adapter. None of them is an example. The four conversation examples load `engine.py` already.
- Card 159: `codesynth` also loads `models.model_call`, which is no adapter.
- Card 160: nothing; the face imports nothing.

## Other points

- **`httpx`.** It stays imported inside the functions of `models/ollama/connection.py` (the form, "Tooling, as installed"), so every example that imports the Ollama adapter at its top still loads without `httpx`.
- **Commands keep their usage.** `conversation/score.py` (145) and `spec_references/walkthrough.py` (158) are commands, so their docstrings hold the usage below the sentence, checked against the code (rule 8, PEP 257).
- **Docstrings the form's list does not name.** `debate.py` and `score.py` get cards because their docstrings name paths that do not exist (`../conversation.py`; `examples.conversation.score`). `scoring.py` (141), `calculator.py` (160), `natural_conversation.py` and `fanout_review.py` (165) open with a heading, not a sentence. `common_ground.py`, `grader.py` (163) and `repair.py` (164) describe a model's judgment that the code discards.
- **`walkthrough.py:185`** prints a usage line with a path that does not exist; card 158 corrects it to match the docstring. Nothing tests the old text.
- **`walkthrough_model_step`** in `calculator.py`, with `WALKTHROUGH_MODEL` and `WALKTHROUGH_TASK`, is called by nothing in either repository. No card deletes it: it is a public function, and pass 1 keeps public names.

## Searches, at `049546fe`

- `ruff check --config ruff-form.toml src/substrate/examples tests/test_installed_public_examples.py`: 5 findings. `D104` on `__init__.py` and `spec_references/__init__.py`; `PLC0415` at `adversarial_pair.py:114` and `:115`; `INP001` on `tool_loop/calculator.py`.
- `pytest tests/test_structure.py --runxfail -k examples`: 16 failed, 12 passed. Each of the 16 has a card above.
- `find src/substrate/examples tests/test_installed_public_examples.py -size 0`: the two `per-turn.md` files.
- `_support` imports, from reading the files: `engine.py:56`, `game_of_life.py:54`, `pair_coding.py:56`, `codesynth.py:48`, `pipeline.py:46` and `:52`, `walkthrough.py:27`.
- `grep` for imports of names ending in `Error` or the form's other error names: one, `engine.py:42` (`RegistrationError`).
- `git grep ScoringError`: defined in `scoring.py:26`; imported by `tests/examples/conversation/test_instruments_scoring.py:13`.
- `git grep per-turn`: the test line 78 and three templates, which name the slot and need no file.

## Cross-package

- `tests/examples/conversation/test_instruments_scoring.py` imports `ScoringError` from `scoring.py`; card 344 moves it to `instruments/exceptions.py` and runs after 141.

## Tests today

`pytest tests/examples tests/test_installed_public_examples.py tests/agents/tool_loop/test_tool_loop_declared.py tests/agents/tool_loop/test_tool_loop.py`: 154 passed, 2 failed. Both failures are in `tests/examples/test_real_model_demos.py`, which runs live Ollama models: `test_ensemble_real_disagreement_and_cancel` and `test_code_review_role_divergence_and_cancel`. No card runs that file. `ruff check` and `ruff format --check` on the group and `mypy src/substrate/examples` pass.

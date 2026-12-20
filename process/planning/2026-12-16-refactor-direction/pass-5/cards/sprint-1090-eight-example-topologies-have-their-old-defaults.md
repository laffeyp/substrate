---
id: 1090
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1090 — eight example topologies have their old defaults

## scope

A caller who leaves a parameter out gets what `pass1-before-build` gave. Pass 4 changed these defaults in eight example topologies, and no line of the plan asks for it.

## prerequisites

- 161 (the folder `example_topologies/`)
- 172, 174 (the fan-out review and the imports of its test)
- 014, 112, 162, 166, 183 (the imports of the other modules and tests)
- 1081 to 1084

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-5/DECK-closing-a.md`, "The defaults that differ"
- `example_topologies/`: `topology.py` of `adversarial_pair/`, `code_evolution/`, `conversation/`, `ensemble/`, `fanout_review/`, `pair_coding/`, `pipeline/` and `recursive_decomposition/`, and `code_evolution/selection.py`
- the eight tests under "Files modified"

## signal contract

### Emits

- none new

### Consumes

- the files under `context_files`

### Invariants

- No command, CI configuration or committed record changes.
- No parameter, type or check changes; only what stands behind a parameter that is left out.

## artifact contract

### Files created

- none

### Files modified

- by the command of step 1: `topology.py` of seven folders
- by hand: `topology.py` of `code_evolution/`, `conversation/`, `pipeline/` and `recursive_decomposition/`
- one test added in each of `tests/example_topologies/`: `adversarial_pair/test_topology.py`, `code_evolution/test_topology.py`, `conversation/test_topology.py`, `ensemble/test_ensemble.py`, `fanout_review/test_fanout_review.py`, `pair_coding/test_topology.py`, `pipeline/test_pipeline.py`, `recursive_decomposition/test_topology.py`

### Edits

1. `deterministic`, from the root of the repository. The line stands once in each of the seven files:

```
for name in adversarial_pair conversation ensemble fanout_review pair_coding pipeline recursive_decomposition; do
  perl -pi -e 's/^        deterministic: bool = False,$/        deterministic: bool = True,/' "example_topologies/$name/topology.py"
done
```

2. The other defaults. Each old line stands once in its file.

| File in `example_topologies/` | Old | New |
| --- | --- | --- |
| `conversation/topology.py` | `        rounds: int,` | `        rounds: int = 3,` |
| `recursive_decomposition/topology.py` | `        task: str,` | `        task: str = "build a feature",` |
| `recursive_decomposition/topology.py` | `        depth: int = 2,` | `        depth: int = 4,` |
| `pipeline/topology.py` | `        faults: Faults = Faults(),` | `        faults: Faults = Faults(once=1),` |
| `code_evolution/topology.py` | `        selection: Selection,` | `        selection: Selection = Selection(),` |

3. The tests. Each is added at the end of its file, after two empty lines.

**`adversarial_pair/test_topology.py`**. Old import: `from substrate import all_divergences`. New: `from substrate import all_divergences, assert_replayable`. Added:

```python
async def test_a_pair_is_deterministic_unless_told_otherwise(tmp_path):
    pair = AdversarialPair(
        writer=DeterministicResponder(seed=1),
        finder=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
    )

    await pair.run(tmp_path)

    assert_replayable(tmp_path, "3a")
```

**`conversation/test_topology.py`**, which imports `assert_replayable` already. Added:

```python
async def test_a_conversation_has_three_rounds_and_is_deterministic_unless_told_otherwise(tmp_path):
    conversation = Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in range(2)],
        prompts=prompt_environment("example_topologies.conversation"),
    )

    await conversation.run(tmp_path)

    assert _order(tmp_path) == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]
    assert_replayable(tmp_path, "3a")
```

**`ensemble/test_ensemble.py`**, which imports `assert_replayable` already. Added:

```python
async def test_an_ensemble_is_deterministic_unless_told_otherwise(tmp_path):
    ensemble = Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("example_topologies.ensemble"),
    )

    await ensemble.run(tmp_path)

    assert_replayable(tmp_path, "3a")
```

**`fanout_review/test_fanout_review.py`**. Above the line `from substrate.event.lifecycle import ProducerCancelled`, one line is added: `from substrate import assert_replayable`. Added:

```python
async def test_a_review_is_deterministic_unless_told_otherwise(tmp_path):
    await _review().run(tmp_path)

    assert_replayable(tmp_path, "3a")
```

**`pair_coding/test_topology.py`**. Old import: `from substrate import all_divergences`. New: `from substrate import all_divergences, assert_replayable`. Added:

```python
async def test_pair_coding_is_deterministic_unless_told_otherwise(tmp_path):
    pair = PairCoding(
        "write solve()",
        driver=DeterministicResponder(seed=1),
        navigator=DeterministicResponder(seed=2),
        prompts=_PROMPTS,
    )

    await pair.run(tmp_path)

    assert_replayable(tmp_path, "3a")
```

**`pipeline/test_pipeline.py`**. Old import: `from substrate import Initial, Producer, Topology, read_record`. New: `from substrate import Initial, Producer, Topology, assert_replayable, read_record`. Added:

```python
async def test_row_one_fails_once_and_the_run_is_deterministic_unless_told_otherwise(tmp_path):
    await Pipeline(ROWS, transformer=Echoes()).run(tmp_path)

    attempts = {row.row: row.attempt for row in recorded(tmp_path, Transformed)}
    assert attempts == {0: 1, 1: 2, 2: 1, 3: 1}
    assert_replayable(tmp_path, "3a")
```

**`recursive_decomposition/test_topology.py`**. Old import: `from substrate import all_divergences`. New: `from substrate import all_divergences, assert_replayable`. Added:

```python
async def test_a_feature_is_split_to_depth_four_and_deterministic_unless_told_otherwise(tmp_path):
    decomposition = RecursiveDecomposition(
        solver=DeterministicResponder(seed=3),
        prompts=prompt_environment("example_topologies.recursive_decomposition"),
    )

    await decomposition.run(tmp_path)

    assert recorded(tmp_path, SubtaskProposed)[0].task == "build a feature :: part 0"
    assert len(recorded(tmp_path, SolutionReached)) == 2**4
    assert_replayable(tmp_path, "3a")
```

**`code_evolution/test_topology.py`**. Added:

```python
async def test_the_two_best_breed_for_four_generations_unless_told_otherwise(tmp_path):
    evolution = CodeEvolution(
        msgspec.structs.replace(_TASK, gate="true"),
        responders=[DeterministicResponder(menu=[_GOOD])],
        prompts=prompt_environment("example_topologies.code_evolution"),
        candidates=3,
    )

    await evolution.run(tmp_path)

    parents = {genome.gen: len(genome.parent_ids) for genome in recorded(tmp_path, Genome)}
    assert parents == {1: 0, 2: 2, 3: 2, 4: 2}
```

4. The format: `uv run --locked --extra dev --python 3.12 ruff format example_topologies tests/example_topologies`.

### Content assertions

- The defaults are the old ones:

```
uv run --locked --extra dev --python 3.12 python -c '
from inspect import signature
from example_topologies.adversarial_pair import AdversarialPair
from example_topologies.code_evolution import CodeEvolution
from example_topologies.code_evolution.selection import Selection
from example_topologies.conversation import Conversation
from example_topologies.ensemble import Ensemble
from example_topologies.fanout_review import FanoutReview
from example_topologies.pair_coding import PairCoding
from example_topologies.pipeline import Faults, Pipeline
from example_topologies.recursive_decomposition import RecursiveDecomposition
def default(topology, name): return signature(topology).parameters[name].default
for topology in (AdversarialPair, Conversation, Ensemble, FanoutReview, PairCoding, Pipeline, RecursiveDecomposition):
    assert default(topology, "deterministic") is True, topology
assert default(Conversation, "rounds") == 3
assert default(Pipeline, "faults") == Faults(once=1)
assert isinstance(default(CodeEvolution, "selection"), Selection)
assert default(RecursiveDecomposition, "depth") == 4
assert default(RecursiveDecomposition, "task") == "build a feature"
'
```

- No command and no CI configuration is touched: `git diff --quiet HEAD -- 'example_topologies/*/command_line.py' 'example_topologies/*/ci_configuration.py' 'example_topologies/*/records'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies tests/example_topologies` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies tests/example_topologies` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies tests/test_structure.py` returns 0

## observation contract

Each new test runs one example topology with those parameters left out, and reads the record. `replay` at level `3a` refuses a record of a Producer that is not declared deterministic. `diff_regenerated_records.py` runs every CI configuration and finds its committed record.

## rules

- 12: `assert_replayable`, `recorded` and the stand-ins of the CI configurations are used as they are.
- 16: `Faults(once=1)` and `Selection()` hold the old numbers in the types that have them now.
- 21: each test makes a topology as a caller does and reads what the run recorded.

## done criteria

Whoever leaves one of these parameters out gets what the function of `pass1-before-build` gave.

## notes

**Who leaves one out.** Every call of the eight classes in the Python of both repositories was listed with `ast`, over `git ls-files "*.py"`, at `36107404` and the head of `pass5` in substrate-ui. Paths are those of that day.

| Caller | What it gives, or gets |
| --- | --- |
| `command_line.py` of the seven folders that have one | gives every one: `deterministic` is true without `--model`, and the rest come from its flags or `FAULTS` |
| `ci_configuration.py` of the same seven | gives every one: `deterministic=True`, `depth=2`, `FAULTS`, `Selection(max_generations=2)` |
| `debate/`, `intel_asymmetry/`, `natural_conversation/`, `prisoners_dilemma/` | each subclass of `Conversation` gives `rounds` and `deterministic` of its own |
| `launch/builders.py:32` of substrate-ui, the app's code review | leaves `deterministic` out and gets `True`, as at `main` before the refactor, where it gave none either. Today it gets `False` |
| `scripts/run_fanout_review.py:36` of substrate-ui | gives `False` |
| `tests/examples/`: `adversarial_pair/test_topology.py:62`, `conversation/test_grader.py:23`, `test_instruments.py:42`, `test_score.py:28` and some calls of `test_topology.py:26`, `ensemble/test_real_model.py:27`, `fanout_review/test_fanout_review.py:23`, `pipeline/test_pipeline.py:41` | leave `deterministic` out and get `True`; none asks for it |
| `docs/design/substrate-as-a-tool.md:52` | a sketch that leaves it out |
| `research/`, `scripts/` of substrate | no call |

No command and no configuration was written on the new values, so none changes.

The classes `Debate`, `IntelAsymmetry`, `NaturalConversation` and `PrisonersDilemma` keep `deterministic=False`. Their parameter is new: the old functions made their own Responders and knew whether these were stand-ins.

`Selection` changes nothing in itself once it is made, so one object serves as the default of every call. `patience` is 3 in it, as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One concept: one change repeated over seven files by a command, and five lines by hand.

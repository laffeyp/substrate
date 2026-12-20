# Deck: no model, cards 281–300

The group is the Game of Life with its two records and its tests, and two new examples, the word count and k-means. The cards are written against `14874fa1`; no source file of the group changed between it and `4f9b2e0e`. Cards 301–320 are unused.

No earlier card of pass 4 changes a file of this group. The cards use what cards 006, 014 and 101 create: `run_flags` and `run_example` of `examples/command_line.py`, the record scripts that take a name, and `recorded` of `tests/support/recorded_events.py`, with which six tests read a record's events as their own types.

## Concerns

From the plan, pass 4, and `CHUNKS.md`:

1. The example leaves the library package for the top-level `examples/`, one folder each, with its own `__main__.py` and its own flags.
2. The topology is a named class whose `__init__` takes the example's own parameters, builds its parts and calls `super().__init__`.
3. No example uses a deprecated form.
4. A Producer's input is a frozen Struct; no `Any`, no positional boolean, no new `@dataclass`.
5. Every example has a committed CI record that a fresh run matches.
6. Examples that use no LLM are added.
7. A test moves with its example, and every behavior the old file checked is checked in the new one (C12).

Templates, `--model` and a real-model walkthrough do not touch this group: none of the three examples calls a model.

## Searches

Run from the root of substrate at `4f9b2e0e`.

### S1. Who names the Game of Life

`git grep -nE 'game_of_life|GameOfLife|[Gg]lider' -- ':!process' ':!docs/specs' ':!.substrate' ':!src/substrate/examples/*/records'`, by file:

```
docs/research/topology-research-directions.md:27,361   the name of the example, no path
src/substrate/examples/README.md:10,53,57              closing
src/substrate/examples/__init__.py:38                  closing
src/substrate/examples/ci_configurations.py:13,46,47,53,54   closing
src/substrate/examples/game_of_life.py                 the old module
tests/examples/test_game_of_life.py                    the old test
tests/examples/test_game_of_life_declared.py           the old test
tests/examples/test_golden_master.py:21,22             closing
```

The records are four files under `src/substrate/examples/{game_of_life,game_of_life_glider}/records/ci_mode.record/`.

In substrate-ui, `git grep -lE 'game_of_life'` outside `process/`, `_deprecated/` and `runs/` finds ten files: three documents, a capture, a fixture README, two files of the scene view, and two tests with their fixture of tool arguments. None imports the module.

### S2. Old forms in the group's files

`grep -nE 'KindBuffer|BufferView|Fragment|ExternalEvent|external=|Embedded|Runtime|Any\b|\.get\(|deterministic: bool|dataclass|definition import|runtime\.'` over the old module and its two tests:

```
game_of_life.py:16,86,89             KindBuffer, in a View of `make` and `decode`
game_of_life.py:17,18,20             the old paths producer.definition, topology.definition, view.definition
game_of_life.py:9,72,85,88,93,95,107,109,139,150   Any
game_of_life.py:96,97,110,112,113,114              a dict read with `get`
game_of_life.py:125                  the boolean `deterministic`
test_game_of_life.py:8,16,37,38      Runtime(root).run(topology)
test_game_of_life_declared.py:9      the old path topology.definition
```

### S3. Paths the cards create

`git ls-files examples tests/examples/game_of_life tests/examples/word_count tests/examples/k_means`: nothing. Card 006 creates `examples/__init__.py` and `examples/command_line.py`; no card here creates or changes either.

### S4. Callers that give an argument of the old functions

`git grep -nE '(blinker|glider|game_of_life_topology)\(' -- '*.py'`: no caller gives a size to `blinker` or `glider`, and none gives `deterministic`.

### Found by reading

- The Predicate of the old `step` reads every `CellNext` so far at each event. `docs/api.md`, "`kind_buffer`", warns of that cost, and a Predicate over `BUDGET_US` three times in a row is quarantined. Card 283.
- The old `world` asks whether its generation is the last, which `threshold_count` decides at the same event. Card 283.
- The `when` of the old `step` is a bare function, which `docs/api.md`, "`Predicate`", calls deprecated. The only two Triggers of the group that have a rule, in cards 283 and 289, hold a `Predicate` in a variable that names it. Its rule is a `lambda`, so the ids are `world-on-cell-next`, as today, and `shuffle-on-mapped`.
- The old module checks that the first grid is rectangular, and no test covered it. Cards 282 and 284 test it.

## Instances and order

Leaves first in each example: the arithmetic, the Topology, the CI configuration, the command line.

| # | Instance | Card |
| --- | --- | --- |
| 1 | `game_of_life.py`: the grid, its rule and its patterns | 281, 282 |
| 2 | `game_of_life.py`: a function that returns a Topology, on old forms, with dict inputs, `Any` and a boolean | 283 |
| 3 | `tests/examples/test_game_of_life.py` | 284 |
| 4 | `tests/examples/test_game_of_life_declared.py` | 285; two of its three checks in 284, and the third is the definition of the class in 283 |
| 5 | the record `game_of_life/records/ci_mode.record`, the blinker | 286 |
| 6 | the record `game_of_life_glider/records/ci_mode.record` | 286 |
| 7 | the Game of Life has no command line | 287, 288 |
| 8 | no word count: the Topology | 289, 290 |
| 9 | no word count: the record | 291 |
| 10 | no word count: the command line | 292, 293 |
| 11 | no k-means: the arithmetic | 294, 295 |
| 12 | no k-means: the Topology | 296, 297 |
| 13 | no k-means: the record | 298 |
| 14 | no k-means: the command line | 299, 300 |

The old module and the old records stay until the closing group removes them, as `CHUNKS.md` says.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 281 | the-grid-knows-the-rule-of-life | add | `examples/game_of_life/__init__.py`, `grid.py` | 006 |
| 282 | the-rule-of-life-is-tested | add | `tests/examples/game_of_life/test_grid.py` | 281 |
| 283 | the-game-of-life-is-a-named-topology | add | `examples/game_of_life/topology.py`, `__init__.py` | 281 |
| 284 | the-game-of-life-is-tested-by-its-record | add | `tests/examples/game_of_life/test_topology.py`; `tests/examples/test_game_of_life.py` removed | 101, 283 |
| 285 | the-second-old-test-of-life-goes | remove | `tests/examples/test_game_of_life_declared.py` removed | 284 |
| 286 | the-game-of-life-has-its-two-records | add | `examples/game_of_life/ci_configuration.py`, and the two records it writes | 014, 283 |
| 287 | the-game-of-life-runs-with-python-m | add | `examples/game_of_life/command_line.py`, `__main__.py` | 006, 283 |
| 288 | the-command-of-life-is-tested | add | `tests/examples/game_of_life/test_command_line.py` | 101, 287 |
| 289 | word-count-maps-and-reduces | add | `examples/word_count/__init__.py`, `topology.py` | 006 |
| 290 | word-count-is-tested-by-its-record | add | `tests/examples/word_count/test_topology.py` | 101, 289 |
| 291 | word-count-has-its-record | add | `examples/word_count/ci_configuration.py`, and the record it writes | 014, 289 |
| 292 | word-count-runs-with-python-m | add | `examples/word_count/command_line.py`, `__main__.py` | 006, 289, 291 |
| 293 | the-command-of-word-count-is-tested | add | `tests/examples/word_count/test_command_line.py` | 101, 292 |
| 294 | the-steps-of-lloyds-algorithm | add | `examples/k_means/__init__.py`, `lloyd.py` | 006 |
| 295 | the-steps-of-lloyds-algorithm-are-tested | add | `tests/examples/k_means/test_lloyd.py` | 294 |
| 296 | k-means-repeats-a-round-until-it-settles | add | `examples/k_means/topology.py`, `__init__.py` | 294 |
| 297 | k-means-is-tested-by-its-record | add | `tests/examples/k_means/test_topology.py` | 101, 296 |
| 298 | k-means-has-its-record | add | `examples/k_means/ci_configuration.py`, and the record it writes | 014, 296 |
| 299 | k-means-runs-with-python-m | add | `examples/k_means/command_line.py`, `__main__.py` | 006, 296, 298 |
| 300 | the-command-of-k-means-is-tested | add | `tests/examples/k_means/test_command_line.py` | 101, 299 |

The three examples share no file. 281–288, 289–293 and 294–300 are three chains that can be built side by side.

## Modules cut from a `topology.py`

The form lets a `topology.py` that holds more than one decision be cut into modules the deck names. Two are:

| Module | What it holds |
| --- | --- |
| `examples/game_of_life/grid.py` | the type of a grid, the rule for one cell, the patch around a cell, and the two patterns |
| `examples/k_means/lloyd.py` | the type of a point, the first centers, the nearest center, and the moved centers |

The word count stays in one `topology.py`: what a word is takes one line of `map_document`, and the partition of a word one line of `shuffle`.

## Gaps in the plan that were filled

| Gap | Filled with | Ground |
| --- | --- | --- |
| The flags of the Game of Life | `--pattern` and `--generations`; the defaults are the blinker and 2 | the two parameters and the defaults of the old function |
| The second record of the Game of Life | `RUNS` has `ci_mode` and `glider` | the form names `ci_mode.record` and `glider.record` |
| What phases the word count has | map, shuffle and reduce, with each document's counts added up in the map | Dean and Ghemawat, "MapReduce" (2004), whose first example it is; the combiner is theirs |
| How a word finds its partition | `crc32` of the word, modulo the number of partitions | the paper's `hash(key) mod R`; Python documentation, `object.__hash__`: the hash of a `str` differs between processes |
| What a word is | `re.findall(r"\w+", text.lower())` | Python documentation, `collections.Counter`, the example over "hamlet.txt" |
| How k-means begins | the first different points | MacQueen (1967); nothing is drawn at random, so the record is the same each time |
| When k-means ends | a round that moves no center, or the number of rounds | Lloyd (1982); 300 rounds is a usual default |
| A center without points | it stays where it is | the mean of no points does not exist, so nothing moves the center; a usual way to treat it |
| Which data the two new examples run on without a file | the documents and the points of their own `ci_configuration.py` | `DECK-shared.md`: an example without `--model` takes its stand-ins from there |
| Who reads the files | `command_line.py`, which hands over texts and points | rule 18; the form, "Files, programs and the choice of a model stay at the edge" |
| What is told of a value the class refuses, or of a file that cannot be read, `csv.Error` among them | a usage error of the parser, exit code 2 | rule 19; argparse documentation, `ArgumentParser.error` |
| What the View of the newest grid is | a View of its own, `grid`, and not `kind_latest` | `kind_latest` gives `None` before the first event, which cannot occur here; ruff `S101` refuses an `assert` |

Every module's place is fixed by the form. No card puts one elsewhere, and none was missing.

## Cross-package

For the closing group:

- `src/substrate/examples/game_of_life.py`, `game_of_life/records/` and `game_of_life_glider/records/` have their new forms after card 286 and can be removed with their two entries in `ci_configurations.py`, the name in `__init__.py`, and the two names in `tests/examples/test_golden_master.py`.
- `examples/__init__.py` gains `game_of_life`, `k_means` and `word_count`.
- `examples/README.md` gains the two new examples. Its row `game_of_life_glider` becomes the record `glider` of `game_of_life`.
- The test that takes the place of the golden master finds four runs here: `ci_mode` and `glider` of the Game of Life, and `ci_mode` of the other two.
- `docs/research/topology-research-directions.md` names `game_of_life_glider` as an example of its own in lines 27 and 361.
- `process/WORKING_AGREEMENT.md` needs no row of this group's beyond those of the folders.

For substrate-ui: nothing. Its scene view draws any event whose payload holds a grid of numbers, and `Generation` keeps its name, its fields and its numbers.

Files outside the group that a card changes: none.

## Probes

Each in the scratchpad, outside any copy of the tree (K3).

- mypy and a run, on a Topology typed for it: a `type` alias as the field of a Struct, a View whose `fold` gives a typed value, a `defaultdict` in an emitted Struct, and Triggers without annotations. mypy passed in strict mode, and two runs with three initial Producers did not diverge.
- A Topology that ends by `threshold_count` while its Producer still emits: after the last counted event the record holds `TerminationMatched` and `RunFinalised` and nothing else, and two runs do not diverge.
- Lloyd's algorithm over the nine points of card 298 and the four of card 297, in a script of its own: the rounds, the centers and the number of moves those cards state.
- argparse takes `-1` as the value of an integer flag; the texts of the errors that cards 293 and 300 expect from `float` and from UTF-8.
- ruff's format and lint under the project's settings on the 25 new files, and mypy in strict mode on the 17 of them under `examples/`, as the cards have them. A script copied the text out of the cards into the scratchpad; none wrote to a card.
- After the review, on such a copy with cards 006 and 101 beside it: the 54 cases of the eight tests pass; each of the four CI runs, made twice, gives the same record, with the numbers of events the cards state and no failed Producer, quarantined Predicate or input that could not be built; ruff and mypy pass.
- After the review, the three commands with input that cannot be used: a folder or a missing file in the place of a file, a number that is not whole, and a field too long for `csv` are usage errors with exit code 2.

## Files read

The four files of `CHUNKS.md`, "no model", were read in full, but for the records, which the record script writes and no card quotes: of those the blinker's manifest and a part of its frames were read, and of the glider's only the size of the files. The parts of the library that the cards call were read in full: the Topology, its runtime, the Bus during a run, the View and the standard Views, the Trigger and its firing, the TerminationPolicy and its recipes, the Producer and its supervisor.

# Sprint 661 — the conversation engine and research_sweep use the Producer's own `Body` type

```yaml
---
id: 661
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (a restated part type gives way to the part's own), as cards 403 and 404 do for the topologies. Written against substrate `fbddbee4` as cards 239 and 568 leave `src/substrate/examples/conversation/engine.py` (207 lines) and card 572 leaves `src/substrate/examples/research_sweep.py` (227 lines). 239 replaces the engine's module docstring with one line (28 lines fewer); 568 and 572 change `substrate.models` import lines in place. None of them changes a line this card quotes except by moving it up; line 31 of `research_sweep.py`, after which step 2 inserts a line, is the line 572 changes.

## scope

Remove the private aliases `_Body = Callable[[Any], AsyncIterator[Any]]` and `_Factory = Callable[[], _Body]` from `src/substrate/examples/conversation/engine.py`, and `_Body` from `src/substrate/examples/research_sweep.py`. Each use of `_Body` is annotated with `Body[Any, Any]`, imported from `substrate.producer`, where the Producer's body type lives; the one use of `_Factory` is annotated with `Callable[[], Body[Any, Any]]`, the type `substrate.producer` gives a Producer's body factory (`Producer.state`). The property to check: neither file defines `_Body` or `_Factory`, both import `Body` from the Producer module, and the tests of both examples pass.

## prerequisites

- 239, 568 (`conversation/engine.py` as they leave it)
- 572 (`research_sweep.py` as it leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/engine.py`, in full (207 lines after cards 239 and 568)
- `src/substrate/examples/research_sweep.py`, in full (227 lines after card 572)
- `src/substrate/producer.py`, lines 23–24 (`class Body[In, Out](Protocol)`), line 39 (`state: Callable[[], Body[In, Out]] | None = None`) and the last line (`__all__`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Annotations and import lines only; no statement inside a function changes, and no record changes.
- The public signature of `instrument` keeps its parameter names and order.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/engine.py`
- `src/substrate/examples/research_sweep.py`

### Steps

Line numbers are those of each file as the prerequisite cards leave it, before any change of this card.

1. In `src/substrate/examples/conversation/engine.py`:
   - line 8, `from collections.abc import AsyncIterator, Callable, Iterable, Sequence`, stays: `Callable` and `AsyncIterator` are still used (`_OutcomeFn`, `instrument`'s `input` and `via`, `speaker`'s return type);
   - line 25, `from substrate.producer import Producer`, becomes `from substrate.producer import Body, Producer`;
   - delete lines 33–35: `_Body = Callable[[Any], AsyncIterator[Any]]`, `_Factory = Callable[[], _Body]` and the blank line after them, so that line 31, `)` (closing the import of `REPAIR_OK`), is followed by two blank lines and `TURN_MAX_TOKENS = 1024`;
   - line 81, `    factory: _Factory,` (in the signature of `instrument`), becomes `    factory: Callable[[], Body[Any, Any]],`;
   - line 122, `) -> _Body:` (closing the signature of `_speaker_factory`), becomes `) -> Body[Any, Any]:`.

   The file is then 204 lines.

2. In `src/substrate/examples/research_sweep.py`:
   - line 7, `from collections.abc import AsyncIterator, Callable`, becomes `from collections.abc import AsyncIterator` (nothing else in the file uses `Callable`);
   - after line 31, `from substrate.language_models.model_call import ModelRequest, ModelUsage, Responder`, insert the line `from substrate.producer import Body` (`Body` is not among the names the package root `substrate` exports, which lines 14–30 import from);
   - delete line 33, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 34 after it, so that the new import line is followed by one blank line and `_MAX_DOC_CHARS = 8_000`;
   - `_Body` becomes `Body[Any, Any]` at line 83, `def _seeder_factory(documents: list[tuple[str, str]]) -> _Body:`; line 91, `def _reader_factory(question: str, responder: Responder) -> _Body:`; line 116, `def _critic_factory(question: str, responder: Responder) -> _Body:`; and line 138, `def _synthesizer_factory(question: str, responder: Responder) -> _Body:`.

   The file is then 226 lines.

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/conversation/engine.py src/substrate/examples/research_sweep.py` (it changes nothing when the steps above are followed).

### Content assertions

- `sh -c "! grep -nE '_Body|_Factory' src/substrate/examples/conversation/engine.py src/substrate/examples/research_sweep.py"` returns 0.
- `grep -qx 'from substrate.producer import Body, Producer' src/substrate/examples/conversation/engine.py` returns 0.
- `grep -qx '    factory: Callable\[\[\], Body\[Any, Any\]\],' src/substrate/examples/conversation/engine.py` returns 0.
- `grep -qx ') -> Body\[Any, Any\]:' src/substrate/examples/conversation/engine.py` returns 0.
- `grep -qx 'from substrate.producer import Body' src/substrate/examples/research_sweep.py` returns 0.
- `sh -c "! grep -q 'Callable' src/substrate/examples/research_sweep.py"` returns 0.
- `test "$(grep -c -- '-> Body\[Any, Any\]:$' src/substrate/examples/research_sweep.py)" = 4` returns 0.
- `test "$(wc -l < src/substrate/examples/conversation/engine.py | tr -d ' ')" = 204` returns 0.
- `test "$(wc -l < src/substrate/examples/research_sweep.py | tr -d ' ')" = 226` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/engine.py src/substrate/examples/research_sweep.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/engine.py src/substrate/examples/research_sweep.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation src/substrate/examples/research_sweep.py src/substrate/examples/debate.py src/substrate/examples/intel_asymmetry.py src/substrate/examples/natural_conversation.py src/substrate/examples/prisoners_dilemma.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py tests/examples/test_topology_replay.py tests/examples/test_topology_pressure.py -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

## observation contract

- The first pytest command passes as before the card; the replay and pressure tests run the four conversation examples' CI configurations and compare their records. `research_sweep.py` has no test of its own; the installed-examples test builds the wheel offline and imports `substrate.examples.research_sweep` from it (up to three minutes; the test's timeout is 180 s).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file restates the Producer body as a `Callable` alias; both annotate their bodies with `Body[Any, Any]` from `substrate.producer`, `instrument` takes a `Callable[[], Body[Any, Any]]`, and every command above returns 0.

## notes

- Instances: `conversation/engine.py:61–62` and `research_sweep.py:33` at `fbddbee4` (`git grep -n '_Body = Callable' -- src/substrate/examples`); deck `DECK-chunk-2-remaining.md`, rows A-2 and A-4. The same restatement in the topologies is cards 403 and 404.
- `substrate.producer` names no alias for a body factory; `Producer.state` is typed `Callable[[], Body[In, Out]] | None`, and `instrument`'s `factory` takes that type with `Any` for both parameters (deck Settled G7).
- The instruments (`conversation/instruments/common_ground.py`, `grader.py`, `repair.py`) pass factories typed `Callable[[], Any]` to `instrument`; `mypy` runs on the whole `conversation` package and on the four examples that call `conversation_topology`, because the change is to a type they meet.
- A probe on scratch copies of the two files at `fbddbee4` with exactly these edits (2026-12-17): `ruff check`, `ruff format --check` and `mypy --strict` passed. No repository file was changed by the probe.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 2 files, one concept.

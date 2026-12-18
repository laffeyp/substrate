# Sprint 660 — adversarial_pair and recursive_decomposition use the Producer's own `Body` type

```yaml
---
id: 660
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (a restated part type gives way to the part's own), as cards 403 and 404 do for the topologies. Written against substrate `fbddbee4` as cards 269 and 566 leave `src/substrate/examples/adversarial_pair.py` (148 lines) and cards 277 and 571 leave `src/substrate/examples/recursive_decomposition.py` (154 lines). 269 and 277 replace each module docstring with one line (21 and 18 lines fewer); 566 and 571 change `substrate.models` import lines in place. None of them changes a line this card quotes except by moving it up.

## scope

Remove the private alias `_Body = Callable[[Any], AsyncIterator[Any]]` from `src/substrate/examples/adversarial_pair.py` and `src/substrate/examples/recursive_decomposition.py`, and annotate each of its uses with `Body[Any, Any]`, imported from `substrate.producer`, where the Producer's body type lives. The property to check: neither file defines `_Body` or imports `Callable`, both import `Body` from the Producer module, and the tests of both examples pass.

## prerequisites

- 269, 566 (`adversarial_pair.py` as they leave it)
- 277, 571 (`recursive_decomposition.py` as they leave it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/adversarial_pair.py`, in full (148 lines after cards 269 and 566)
- `src/substrate/examples/recursive_decomposition.py`, in full (154 lines after cards 277 and 571)
- `src/substrate/producer.py`, lines 23–24 (`class Body[In, Out](Protocol)`) and the last line (`__all__`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Annotations and import lines only; no statement inside a function changes, and no record changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/adversarial_pair.py`
- `src/substrate/examples/recursive_decomposition.py`

### Steps

Line numbers are those of each file as the prerequisite cards leave it, before any change of this card.

1. In `src/substrate/examples/adversarial_pair.py`:
   - line 7, `from collections.abc import AsyncIterator, Callable`, becomes `from collections.abc import AsyncIterator` (nothing else in the file uses `Callable`);
   - line 19, `from substrate.producer import Producer`, becomes `from substrate.producer import Body, Producer`;
   - delete line 23, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 24 after it, so that line 21, `from substrate.view import kind_buffer`, is followed by two blank lines and `class Artifact(Struct, frozen=True):`;
   - `_Body` becomes `Body[Any, Any]` at line 47, `def _writer_body(responder: Responder) -> _Body:`, and at line 66, `def _finder_body(responder: Responder) -> _Body:`.

   The file is then 146 lines.

2. In `src/substrate/examples/recursive_decomposition.py`:
   - line 7, `from collections.abc import AsyncIterator, Callable`, becomes `from collections.abc import AsyncIterator` (nothing else in the file uses `Callable`);
   - line 17, `from substrate.producer import Producer`, becomes `from substrate.producer import Body, Producer`;
   - delete line 20, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 21 after it, so that line 18, `from substrate.trigger import Trigger`, is followed by two blank lines and `class _Vocab(StrEnum):`;
   - line 49, `def _planner_factory(root_task: str, fanout: int) -> _Body:`, becomes `def _planner_factory(root_task: str, fanout: int) -> Body[Any, Any]:`;
   - line 85, `def _guard_factory() -> _Body:`, becomes `def _guard_factory() -> Body[Any, Any]:`;
   - line 62, `def _solver_factory(max_depth: int, fanout: int, responder: Responder, runaway: bool) -> _Body:`, becomes these three lines, the form `ruff format` gives the signature once it passes 100 columns:

```python
def _solver_factory(
    max_depth: int, fanout: int, responder: Responder, runaway: bool
) -> Body[Any, Any]:
```

   The file is then 154 lines (two deleted, two added).

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/adversarial_pair.py src/substrate/examples/recursive_decomposition.py` (it changes nothing when the steps above are followed).

### Content assertions

- `sh -c "! grep -nE '_Body|Callable' src/substrate/examples/adversarial_pair.py src/substrate/examples/recursive_decomposition.py"` returns 0.
- `grep -qx 'from substrate.producer import Body, Producer' src/substrate/examples/adversarial_pair.py` returns 0, and so does the same command on `src/substrate/examples/recursive_decomposition.py`.
- `grep -qx 'from collections.abc import AsyncIterator' src/substrate/examples/adversarial_pair.py` returns 0, and so does the same command on `src/substrate/examples/recursive_decomposition.py`.
- `test "$(grep -c -- '-> Body\[Any, Any\]:$' src/substrate/examples/adversarial_pair.py)" = 2` returns 0.
- `test "$(grep -c -- '-> Body\[Any, Any\]:$' src/substrate/examples/recursive_decomposition.py)" = 3` returns 0.
- `test "$(wc -l < src/substrate/examples/adversarial_pair.py | tr -d ' ')" = 146` returns 0.
- `test "$(wc -l < src/substrate/examples/recursive_decomposition.py | tr -d ' ')" = 154` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/adversarial_pair.py src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/adversarial_pair.py src/substrate/examples/recursive_decomposition.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/adversarial_pair.py src/substrate/examples/recursive_decomposition.py src/substrate/examples/ci_configurations.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_adversarial_pair.py tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_replay.py tests/examples/test_topology_pressure.py -q`

## observation contract

- The pytest command passes as before the card; the replay and pressure tests run both examples' CI configurations and compare their records, so an unchanged record is checked here.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither example restates the Producer body as a `Callable`; both annotate their bodies with `Body[Any, Any]` from `substrate.producer`, and every command above returns 0.

## notes

- Instances: `adversarial_pair.py:44` and `recursive_decomposition.py:38` at `fbddbee4` (`git grep -n '_Body = Callable' -- src/substrate/examples`); deck `DECK-chunk-2-remaining.md`, rows A-1 and A-3. The same restatement in the topologies is cards 403 and 404 (`DECK-chunk-2-topologies.md`, instances T-P1 to T-P4).
- A probe on scratch copies of the two files at `fbddbee4` with exactly these edits (2026-12-17): `ruff check` passed, `ruff format --diff` asked only for the three-line `_solver_factory` signature given in step 2, and `mypy --strict` passed. No repository file was changed by the probe.
- `ci_configurations.py` is in the `mypy` command because it calls both topology functions.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 2 files, one concept.

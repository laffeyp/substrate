# Sprint 403 — best_of_n and code_review use the Producer's own `Body` type

```yaml
---
id: 403
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (a restated part type gives way to the part's own). Written against substrate `fbddbee4`, as cards 399 and 402 leave the two files.

## scope

Remove the private alias `_Body = Callable[[Any], AsyncIterator[Any]]` from `src/substrate/topologies/best_of_n/__init__.py` and `src/substrate/topologies/code_review/__init__.py`, and annotate each of its uses with `Body[Any, Any]`, imported from `substrate.producer`, where the Producer's body type lives. The property to check: neither file defines `_Body`, and both import `Body` from the Producer module.

## prerequisites

- 399
- 402

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/best_of_n/__init__.py`, in full (161 lines after card 399)
- `src/substrate/topologies/code_review/__init__.py`, in full (158 lines after card 402)
- `src/substrate/producer.py`, lines 20–40 and 92 (`class Body[In, Out](Protocol)` and `__all__`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Annotations only; no statement that runs changes, and the committed record `src/substrate/topologies/code_review/records/ci_mode.record` still matches.
- The public signature of `best_of_n_fragment` keeps its parameter names and defaults.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/code_review/__init__.py`

### Steps

Line numbers are those of each file as cards 399 and 402 leave it.

1. In `src/substrate/topologies/best_of_n/__init__.py`:
   - line 17, `from ...producer import Producer`, becomes `from ...producer import Body, Producer`;
   - delete line 32, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 33 after it, so that the blank line after `__all__`'s `]` is followed by one more blank line and `class _Kind(StrEnum):`;
   - in the five lines that follow, `_Body` becomes `Body[Any, Any]` (numbers before the deletion): line 59 `def _seeder_body(n: int) -> _Body:`, line 68 `def _select_first_judge_body(n: int, max_rounds: int) -> _Body:`, line 93 `    draft_body: _Body,`, line 94 `    validate_body: _Body,`, line 95 `    judge_body: _Body | None = None,`.
   - The line `from collections.abc import AsyncIterator, Callable` stays: `AsyncIterator` and `Callable` are still used (`AsyncIterator[Draft]`, `Callable[[Ctx[Draft]], dict[str, Any]]`).
2. In `src/substrate/topologies/code_review/__init__.py`:
   - line 8, `from collections.abc import AsyncIterator, Callable, Mapping`, becomes `from collections.abc import AsyncIterator, Mapping`;
   - line 20, `from ...producer import Producer`, becomes `from ...producer import Body, Producer`;
   - delete line 27, `_Body = Callable[[Any], AsyncIterator[Any]]`, and the blank line 28 after it, so that line 26 (blank) is followed by `DEFAULT_ROLES: tuple[str, ...] = (...)`;
   - `_Body` becomes `Body[Any, Any]` at line 63, `) -> _Body:` (closing the signature of `_reviewer_factory`), and at line 89, `def _judge_factory(responder: Responder) -> _Body:`.

### Content assertions

- `sh -c "! grep -n '_Body' src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py"` returns 0.
- `grep -qx 'from ...producer import Body, Producer' src/substrate/topologies/best_of_n/__init__.py` returns 0, and so does the same command on `src/substrate/topologies/code_review/__init__.py`.
- `grep -qx '    judge_body: Body\[Any, Any\] | None = None,' src/substrate/topologies/best_of_n/__init__.py` returns 0.
- `grep -qx 'def _judge_factory(responder: Responder) -> Body\[Any, Any\]:' src/substrate/topologies/code_review/__init__.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py src/substrate/examples/best_of_n_verified.py src/substrate/examples/fanout_review.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py research/tests/swebench/solver/test_swebench_repair.py -q`

## observation contract

- No record changes by design; `test_code_review_golden_master.py` compares the committed record. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file defines `_Body`, both annotate their Producer bodies with `Body[Any, Any]` from `substrate.producer`, and every command above returns 0.

## notes

- Inventory instances T-P1 and T-P2 (`DECK-chunk-2-topologies.md`).
- `mypy` also runs on the two `src` callers, `examples/best_of_n_verified.py` (calls `best_of_n_fragment`) and `examples/fanout_review.py` (calls `code_review_topology`), because the change is to types they meet. A probe on a scratch module (recorded in the deck) showed `mypy --strict` accepts a `Callable[[Any], AsyncIterator[Any]]` where `Body[Any, Any]` is expected and the reverse.
- Every line the replacement lengthens stays under the 100-column limit; the two split signatures (`_reviewer_factory`) stay split because their joined form passes 100 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present.
- [x] Sprint sweet spot honored: 2 files, one concept.

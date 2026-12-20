---
id: 1125
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1125 — the performance probe names its inputs

## scope

Finish `src/substrate_testing/conformance/performance.py` alone. Name its admission bound and local values, and type ignored inputs as `object`. Preserve the exact reference topology, measurement boundary, defaults and zero-rate fallback.

## prerequisites

- 112, 114, 115, 1124. This replaces the performance half of 116, after 1124 and before 117. Do not build 116.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/conformance/performance.py`
- `src/substrate_testing/conformance/record_checks.py`, after 1124
- `tests/substrate_testing/conformance/test_performance.py`
- `tests/substrate_testing/conformance/test_conformance.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- The public signature stays `measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]`.
- `_BURST` stays 20,000; admission stays 4096; ten frozen `Beat0`–`Beat9` Structs each hold `n: int`; five never-firing triggers per kind and one counting view per kind stay.
- One deterministic beater cycles through the types, starts with `None`, and ends on the first completed Producer. The topology still uses `NoFsync`.
- The clock starts after constructing the topology and ends immediately after its run. Counting the record remains outside that timed interval. Nonpositive elapsed time still returns rate 0.0.
- No test, condition, detail, timing bound or committed record changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_testing/conformance/performance.py`

### Edits

The file is that of `76ec9492`, as 112 leaves it. Card 1124 does not edit it. Apply these exact replacements.

At lines 24–27, old:

```python
_BURST = 20_000


_KINDS = 10
```

New:

```python
_BURST = 20_000
_ADMISSION = 4096
_KINDS = 10
```

At lines 32–38, old:

```python
def _never(number: int) -> Predicate[Any]:

    def never(_context: Any) -> bool:
        return False

    never.__name__ = f"never{number}"
    return Predicate(never)
```

New:

```python
def _never(number: int) -> Predicate[object]:
    def never(_context: object) -> bool:
        return False

    never.__name__ = f"never{number}"
    return Predicate(never)
```

At lines 41–47, old:

```python
def _reference_topology(burst: int) -> Topology:

    async def beater(_input: Any) -> AsyncIterator[Any]:
        for n in range(burst):
            yield _BEAT_TYPES[n % _KINDS](n=n)

    beat_producer: Producer[Any, Any] = Producer(beater, _BEAT_TYPES, deterministic=True)
```

New:

```python
def _reference_topology(burst: int) -> Topology:
    async def beater(_input: object) -> AsyncIterator[Any]:
        for n in range(burst):
            yield _BEAT_TYPES[n % _KINDS](n=n)

    beat_producer: Producer[None, Any] = Producer(beater, _BEAT_TYPES, deterministic=True)
```

At lines 66–73, old:

```python
async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topo = _reference_topology(burst)
    started = time.perf_counter()
    await topo.run(root, fsync=NoFsync(), admission=4096)
    elapsed = time.perf_counter() - started
    n = sum(1 for _ in read_record(root))
    rate = n / elapsed if elapsed > 0 else 0.0
    return rate, n
```

New:

```python
async def measure_append_rate(root: Path, *, burst: int = _BURST) -> tuple[float, int]:
    topology = _reference_topology(burst)
    started = time.perf_counter()
    await topology.run(root, fsync=NoFsync(), admission=_ADMISSION)
    elapsed = time.perf_counter() - started
    appended = sum(1 for _ in read_record(root))
    rate = appended / elapsed if elapsed > 0 else 0.0
    return rate, appended
```

### Content assertions

Each returns 0:

- `grep -Fq '_ADMISSION = 4096' src/substrate_testing/conformance/performance.py`
- `grep -Fq 'def never(_context: object) -> bool:' src/substrate_testing/conformance/performance.py`
- `grep -Fq 'async def beater(_input: object) -> AsyncIterator[Any]:' src/substrate_testing/conformance/performance.py`
- `grep -Fq 'rate = appended / elapsed if elapsed > 0 else 0.0' src/substrate_testing/conformance/performance.py`

### Command exit codes

All return 0, from the substrate repository root:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 src/substrate_testing/conformance/performance.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing`
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/conformance tests/test_structure.py`

## observation contract

Run `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`; it returns 0 and checks 10–14, 16 and 17 print `PASS`. The conformance tests run check 15 with performance enabled, accept its measured PASS or FAIL, and require `appends/sec` in its detail. `test_performance.py` keeps its existing opt-in floor gate and ordinary real-number test. Do not change the gate or its 60-second bounds.

## rules

- 12: retain the installed `msgspec.defstruct` factory and the existing `Predicate`, `Producer`, `Topology`, `Trigger`, `kind_count`, `threshold_count`, `NoFsync` and `read_record` APIs.
- 14 and 18: topology construction stays separate from the timed run and record count. No new helper mixes a file mutation with an expected-count query.
- 15 and 16: no new class or annotation-generated constructor. The existing dynamic frozen event Structs stay. Their heterogeneous output retains the existing nested `Any` type, as in 116; ignored inputs no longer take `Any`.
- 17: `topology` and `appended` name their values; `_ADMISSION` names the unchanged bound.

## done criteria

Ignored inputs have real types, local names state their meaning, and the unchanged reference topology passes its checks.

## notes

Unlike superseded 116, this card keeps the existing nonpositive-elapsed branch. Removing it would change a condition without authorization. Commit through `git -c core.hooksPath=.githooks commit -m "pass 5, card 1125: the performance probe names its inputs"`; never skip the hook. No BLACKBOARD or test edits.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context covers the module and its public checks.
- [x] Signal contract is none — behavior-preserving.
- [x] Assertions and commands require exit 0.
- [x] Observation retains 116's command and measured-rate test.
- [x] One source module; no test removed.

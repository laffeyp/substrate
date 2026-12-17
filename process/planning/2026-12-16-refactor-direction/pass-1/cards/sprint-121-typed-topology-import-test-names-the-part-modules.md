# Sprint 121 — `test_trigger_import_orders_and_exports` names the modules `substrate.predicate` and `substrate.trigger`, not the files under `trigger/`

```yaml
---
id: 121
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`, as sprint 092 leaves `tests/kernel/test_typed_topology.py` (092 changes lines 32 and 35 only; this card quotes lines 52–55 and 76–95, which 092 does not touch).

## scope

Change `test_trigger_import_orders_and_exports` in `tests/kernel/test_typed_topology.py` so that it imports only `substrate.predicate` and `substrate.trigger`, never `substrate.predicate.definition`, `substrate.trigger.context` or `substrate.trigger.definition`, and asserts no file path under `trigger/`. It keeps every other check: each module imports first and alone, with and without a bare `substrate` package; `substrate.trigger.__all__` is the same eleven names; `Predicate` is the object `substrate.predicate` holds; each of the eleven names is bound in the Trigger module's namespace once read; `Predicate`'s argument is `Ctx`; an unknown name raises `AttributeError`; and, without the bare package, each name `substrate` exports is the same object. It adds one check that the old test made through the file paths: under a bare package, importing `substrate.trigger` first does not load `substrate.predicate` (deck, Settled 11). The property to check: the test file names none of the three inner modules and no path under `trigger/`, and the test passes now, while `predicate/` and `trigger/` are folders, and after cards 122, 123, 125 and 128 make them `predicate.py` and `trigger.py`.

## prerequisites

- 048 (`substrate.predicate` holds `Predicate`), 052, 053 (`substrate.trigger` defines `Ctx` and the ten other names but `Predicate`, and serves `Predicate` through its module `__getattr__`), 109 (neither package imports the other's inner modules)
- 092 (the file's imports; deck order)
- Deck order: this card runs after 120 and before 122. Cards 122, 123, 125 and 128 name it as a prerequisite.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_typed_topology.py` (290 lines)
- `src/substrate/trigger/__init__.py` and `src/substrate/predicate/__init__.py`, as cards 048, 052, 053 and 109 leave them (read only; not changed)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only the parametrize list of `first_module` (lines 52–55) and lines 76–95 of the script change. The rest of the script (lines 61–75 and 96–107), the `subprocess.run` call and the two assertions on its result (lines 108–114), and every other test in the file are not touched.
- The test is changed, not removed (checklist C12). It names the modules `substrate.predicate.definition`, `substrate.trigger.context` and `substrate.trigger.definition` and the files `trigger/context.py` and `trigger/definition.py`, which cards 122 and 123 remove and card 128 moves. Its `first_module` cases go from four to two, because the two inner modules of `trigger/` and the one of `predicate/` stop existing; it then runs four times instead of eight.
- No source file changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_typed_topology.py`

### Steps

1. Replace lines 52–55, the four values of the `first_module` parametrize list, with two lines. Lines 49–51 and 56–58 stay; the list keeps its trailing comma, so `ruff format` keeps it one value a line.

   Old:

```python
        "substrate.predicate.definition",
        "substrate.trigger.context",
        "substrate.trigger.definition",
        "substrate.trigger",
```

   New:

```python
        "substrate.predicate",
        "substrate.trigger",
```

2. Lines 76–95 have become lines 74–93. Replace them, inside the script string, with the eighteen lines below. The script's lines are not indented. The line before (`    sys.modules["substrate"] = package`) and the line after (`try:`) stay.

   Old:

```python
importlib.import_module(sys.argv[2])
facade = importlib.import_module("substrate.trigger")
context = importlib.import_module("substrate.trigger.context")
predicate = importlib.import_module("substrate.predicate.definition")
definition = importlib.import_module("substrate.trigger.definition")
assert Path(context.__file__).resolve() == source / "substrate/trigger/context.py"
assert Path(definition.__file__).resolve() == source / "substrate/trigger/definition.py"
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy",
}
assert set(facade.__all__) == expected
for name in expected:
    owner = context if name == "Ctx" else predicate if name == "Predicate" else definition
    value = getattr(facade, name)
    assert value is getattr(owner, name)
    assert facade.__dict__[name] is value
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
```

   New:

```python
importlib.import_module(sys.argv[2])
if isolated and sys.argv[2] == "substrate.trigger":
    assert "substrate.predicate" not in sys.modules
facade = importlib.import_module("substrate.trigger")
predicate = importlib.import_module("substrate.predicate")
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy",
}
assert set(facade.__all__) == expected
for name in expected:
    value = getattr(facade, name)
    if name == "Predicate":
        assert value is predicate.Predicate
    assert facade.__dict__[name] is value
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is facade.Ctx
assert result is bool
```

### Content assertions

- `sh -c "! grep -qE 'predicate\.definition|trigger\.context|trigger\.definition|trigger/' tests/kernel/test_typed_topology.py"` returns 0.
- `grep -c '^        "substrate.predicate",$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '^        "substrate.trigger",$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '^predicate = importlib.import_module("substrate.predicate")$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '^    assert "substrate.predicate" not in sys.modules$' tests/kernel/test_typed_topology.py` prints `1`.
- `grep -c '^assert get_origin(arguments\[0\]) is facade.Ctx$' tests/kernel/test_typed_topology.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_typed_topology.py)" -eq 286` returns 0 (290, less two lines in step 1 and two in step 2).
- `grep -cE '^(async )?def test_' tests/kernel/test_typed_topology.py` prints `8`.
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py --collect-only -q -k test_trigger_import_orders_and_exports` prints four test ids and exits 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q` reports `11 passed`: four import-order cases (two first modules, each with and without a bare package) and seven other tests. Before this card the file reported fifteen; the four cases fewer are the cases that imported `substrate.predicate.definition`, `substrate.trigger.context` or `substrate.trigger.definition` first, with and without a bare package, modules that cards 122 and 123 remove.
- The same command, run again after cards 122, 123, 125 and 128 (each lists it in its own observation contract), reports `11 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`test_trigger_import_orders_and_exports` imports only `substrate.predicate` and `substrate.trigger`, asserts no path under `trigger/`, passes its four cases while the parts are folders, and every command above returns 0.

## notes

- Inventory instance T1, the second half; card 092 did the file's imports. Deck row 121: "`test_trigger_import_orders_and_exports` names the modules `substrate.predicate` and `substrate.trigger` and stops asserting the two file paths under `trigger/`". The binding conditions are those of "Chunk 1b corrections", what chunks 1c and 1d need, "Card 121".
- Why each check still holds while the parts are folders (after 053 and 109) and after they are modules (after 125 and 128):
  - `facade.__dict__[name] is value`: ten names are bound by the class statements and assignments of the Trigger module (card 053 puts them in `trigger/__init__.py`; card 128 moves that file whole). `Predicate` is bound by the module `__getattr__`, which ends `globals()[name] = value` (card 053, step 3; card 128 changes only its import's dots).
  - `value is predicate.Predicate`: `__getattr__` imports `Predicate` from the Predicate module, `..predicate` after card 109 and `.predicate` after card 128.
  - `get_origin(arguments[0]) is facade.Ctx`: the Predicate module imports `Ctx` from the Trigger module at module level (Settled 11), so the argument of `Predicate.__value__` is the class `facade.Ctx`.
  - `"substrate.predicate" not in sys.modules` after importing `substrate.trigger` first under a bare package: the Trigger module imports `Predicate` only under `TYPE_CHECKING` (Settled 11). Card 128 asserts the same property of `trigger.py` in its own content assertions.
- The old test checked the identity of each name against the module that defined it. With the parts as single modules, the Trigger module defines ten of the eleven names itself, so "the facade holds the object its defining module holds" becomes "the module's namespace holds it", which `facade.__dict__[name] is value` checks.
- Under the non-isolated cases the script still runs lines 102–105 (`import substrate` and the identity of each exported name); they are unchanged.
- The script is a string run in a subprocess with `-I`; `ruff` does not lint it, and `ruff format` leaves string contents alone.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.

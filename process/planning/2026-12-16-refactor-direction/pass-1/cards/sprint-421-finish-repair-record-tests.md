---
id: 421
status: pending
phase: 1
pass_kind: docs
---

# Sprint 421 — finish the repair-record tests

## scope

Finish `research/tests/swebench/solver/test_bundled_swebench_repair.py` and `research/tests/swebench/solver/test_swebench_repair_declared_384.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_bundled_swebench_repair.py`
- `research/tests/swebench/solver/test_swebench_repair_declared_384.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_bundled_swebench_repair.py`
- `research/tests/swebench/solver/test_swebench_repair_declared_384.py`

### Edits

**`research/tests/swebench/solver/test_bundled_swebench_repair.py`**, lines 3–14. Old:

```
"""`swebench_repair` is research: its CI factory is
`research.swebench.solver.ci_configuration.swebench_repair_ci`, and the committed CI record
round-trips.

- `swebench_repair_ci()` returns a `Topology`.
- The committed record at `research/swebench/solver/records/ci_mode.record` reads back
  cleanly, contains a `RepairSummary` terminal, and includes the `SelectedPatch` +
  `RunFinalised` events the topology's contract mandates.

Fixture-repo path: the factory uses `SUBSTRATE_CI_FIXTURE_ROOT` when set; tests point it at
a tmpdir so a fresh test box works without a pre-existing `~/.substrate/ci-fixtures/`.
"""
```

New:

```
"""Tests the SWE-bench repair CI factory and its committed run record."""
```

**`research/tests/swebench/solver/test_swebench_repair_declared_384.py`**, lines 3–22. Old:

```
"""Sprint 384 — swebench_repair converted to compose ``best_of_n_fragment``.

Stage 5, group 5 (the last conversion). ``swebench_repair_topology`` was the only bespoke builder in
group 5: a ``topo(b)`` running the pre-phase (LOCALIZE) and post-phase (SELECT + OUTCOME) around a
call to the ``best_of_n_correction`` builder. It is now a frozen ``Topology`` composing
``best_of_n_fragment`` (card 380) for the loop, with the pre/post phases declared from typed parts.

``swebench_repair`` has a committed ``ci_mode`` record, so the equivalence compares a fresh CI run
of the converted declaration against the OLD committed record under a committed old->new name map
(card 359's ``all_divergences``). The conversion moves only each Producer's ``fingerprint.qualname``
— every factory ``<lambda>`` becomes the body function the declaration composes from — so the map
carries exactly those seven qualname renames. The seven Producer kinds (``localizer`` / ``seeder`` /
``drafter`` / ``validator`` / ``judge`` / ``selector`` / ``outcome``), the seven Trigger ids
(``seed`` / ``draft`` / ``validate`` / ``judge`` / ``selector`` / ``outcome-ok`` / ``outcome-fail``)
and the four Views are pinned to the committed record's names, so nothing else moves. Card 363's
slot-ordering determinism (the gate in ``repair_validate_factory``, unchanged) is preserved: a fresh
CI run is reproducible.

The map is committed under ``research/tests/swebench/solver/name_map_swebench_repair_384.json``.
"""
```

New:

```
"""Tests the declared SWE-bench repair topology against its committed record and its reruns."""
```

### Content assertions

- `grep -qxF '"""Tests the SWE-bench repair CI factory and its committed run record."""' research/tests/swebench/solver/test_bundled_swebench_repair.py`
- `grep -qxF '"""Tests the declared SWE-bench repair topology against its committed record and its reruns."""' research/tests/swebench/solver/test_swebench_repair_declared_384.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The file name `test_swebench_repair_declared_384.py` keeps its number: test files stay where they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

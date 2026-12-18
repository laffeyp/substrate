# Deck: tests-kernel (cards 211–250)

Files: the 42 under `tests/kernel/`, `tests/library/` and `tests/topology/`, read at `049546fe` on `pass1-run2`. 40 have a card and 2 meet the form. Card 250 and the error imports follow the form as of `38ae3d70`.

## What the pass asks of these files

From the plan and `WRITER.md`: imports of `substrate._support` go to the module the form names for each piece, and so do imports of an error class from any other old path; each module opens with one plain sentence with no history and no path that does not exist; a path a test names changes with the layout.

## Files and cards

Every card is kind `finish`, one file each. "Docstring" means the card changes nothing else. The `core` cards were not written when this deck was, so a prerequisite names the module a `core` card creates.

| Card | File | Changes | Needs from `core` |
| --- | --- | --- | --- |
| 211 | `tests/kernel/robustness_topologies.py` | imports, docstring | `runtime/payload_resolution.py`, `view/definition.py` |
| 212 | `tests/kernel/test_append_at_rest.py` | imports, docstring | `runtime/payload_resolution.py`, `event/kinds.py`, `exceptions.py`, `runtime/exceptions.py` |
| 213 | `tests/kernel/test_attach.py` | docstring | none |
| 214 | `tests/kernel/test_budget.py` | docstring | none |
| 215 | `tests/kernel/test_budget_wall_seconds.py` | docstring | none |
| 216 | `tests/kernel/test_cancel_before_start.py` | import, docstring | `event/kinds.py` |
| 217 | `tests/kernel/test_cancel_others.py` | docstring | none |
| 218 | `tests/kernel/test_cancel_producer.py` | import, docstring | `event/kinds.py` |
| 219 | `tests/kernel/test_declaration_state_shared.py` | docstring | none |
| 220 | `tests/kernel/test_error_hierarchy.py` | imports, docstring | `exceptions.py`, `record/exceptions.py` |
| 221 | `tests/kernel/test_errors_name_the_value.py` | imports, docstring, scanned path `bus.py` to `bus/bus.py` | `event/kinds.py`, `utils.py`, `bus/bus.py` |
| 222 | `tests/kernel/test_event_types.py` | docstring | none |
| 223 | `tests/kernel/test_external_event.py` | import, docstring | `exceptions.py` |
| 224 | `tests/kernel/test_failure_frames.py` | import, docstring | `view/definition.py` |
| 225 | `tests/kernel/test_inject_event.py` | import, docstring | `exceptions.py` |
| 226 | `tests/kernel/test_input_check.py` | import, docstring | `exceptions.py` |
| 227 | `tests/kernel/test_input_isolation.py` | import, docstring | `view/definition.py` |
| 228 | `tests/kernel/test_lifecycle_structs.py` | imports, docstring | `event/kinds.py`, `encoding.py`, `runtime/lifecycle_events.py` |
| 229 | `tests/kernel/test_liveness.py` | docstring | none |
| 230 | `tests/kernel/test_locking.py` | import, docstring | `exceptions.py` |
| 231 | `tests/kernel/test_on_failure.py` | docstring | none |
| 232 | `tests/kernel/test_producer_runs_from_declaration.py` | import, docstring | `producer/definition.py` |
| 233 | `tests/kernel/test_producer_timeout_error.py` | import, docstring | `event/kinds.py` |
| 234 | `tests/kernel/test_record_runs.py` | docstring | none |
| 235 | `tests/kernel/test_resume.py` | import, docstring | `exceptions.py` |
| 236 | `tests/kernel/test_robustness_failures.py` | imports, docstring | `view/definition.py`, `exceptions.py` |
| 237 | `tests/kernel/test_robustness_ingestion.py` | imports, docstring | `runtime/payload_resolution.py`, `encoding.py` |
| 238 | `tests/kernel/test_robustness_storage_and_cooldown.py` | imports, docstring | `runtime/payload_resolution.py`, `exceptions.py` |
| 239 | `tests/kernel/test_routes.py` | docstring | none |
| 240 | `tests/kernel/test_run_finalised_is_terminal.py` | import, docstring | `event/kinds.py` |
| 241 | `tests/kernel/test_runtime.py` | docstring | none |
| 242 | `tests/kernel/test_runtime_liveness.py` | imports, docstring | `event/kinds.py`, `exceptions.py`, `runtime/run_result.py`, `runtime/lifecycle_events.py` |
| 243 | `tests/kernel/test_subscription_index.py` | docstring | none |
| 244 | `tests/kernel/test_to_registration.py` | docstring | none |
| 245 | `tests/kernel/test_vocabulary_parity.py` | import, docstring | `utils.py` |
| 246 | `tests/kernel/typed_topology_negatives.py` | docstring | none |
| 247 | `tests/library/test_composition.py` | imports, docstring | `view/definition.py`, `producer/exceptions.py` |
| 248 | `tests/library/test_guides_import.py` | docstring | none |
| 249 | `tests/library/test_joins.py` | import, docstring | `view/definition.py` |
| 250 | `tests/kernel/test_typed_topology.py` | sets `predicate.Ctx` before reading the alias, docstring | the `Ctx` import moved in `predicate/definition.py` |
| none | `tests/kernel/test_hold_resumed_run_start.py` | meets the form | |
| none | `tests/topology/test_builder_equivalence.py` | meets the form | |

The two files that meet the form import nothing from `_support`, open with one line with no history, and pass `ruff check --config ruff-form.toml`. The docstring of `test_builder_equivalence.py` is a noun phrase; the form accepts the same shape in `trigger/__init__.py` by leaving it off its docstring list.

## Card 250: `tests/kernel/test_typed_topology.py`

The target breaks one of its assertions, lines 93–95:

```python
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
```

The form ("Package faces") moves the `Ctx` import in `predicate/definition.py` under `if TYPE_CHECKING:`. `Predicate.__value__` evaluates `Callable[[Ctx[E]], bool]` in that module when it is read, finds no `Ctx`, and raises `NameError`. This test is the only reader of `__value__` in `src`, `tests` and `research`. All eight cases of `test_trigger_import_orders_and_exports` fail from the `core` card that moves the import until card 250 is built. Card 250 puts `context.Ctx` into the module first, as the form says, and keeps the three assertions.

Each other assertion against the target tree:

| Lines | Asserts | In the target |
| --- | --- | --- |
| 52–55 | `predicate.definition`, `trigger.context`, `trigger.definition`, `trigger` each import first | holds: the form's import change removes the cycle |
| 71–74 | the same with `substrate/__init__.py` not run | holds: none of the four needs a name from the package face |
| 81 | `trigger/context.py` is the file of `trigger.context` | holds: the tree keeps it |
| 82 | `trigger/definition.py` is the file of `trigger.definition` | holds: the tree keeps it |
| 87 | `trigger.__all__` is exactly eleven names | holds: the form keeps exactly those eleven, without `TriggerContext` |
| 88–92 | each name is the object its owner module defines, and is in the package `__dict__` | holds |
| 93–95 | `Predicate.__value__` names `Ctx` and `bool` | breaks; card 250 |
| 96–101 | an unknown name raises `AttributeError` | holds without `__getattr__` |
| 102–105 | `substrate` exports the same objects | holds |
| 46, 148–162 | mypy rejects the four mistakes in `typed_topology_negatives.py` | holds: mypy reads `TYPE_CHECKING` imports |

## Searches, at `049546fe`

- `git ls-files tests/kernel tests/library tests/topology`: 42 files.
- `grep -n "_support"` over them: 21 files import `substrate._support`, the 19 under `tests/kernel/` and 2 under `tests/library/` in the form's table.
- `ruff check --config ruff-form.toml` over them: 6 findings, all `D100`, in the files of cards 211, 220, 234, 236, 238 and 240.
- `ast.get_docstring` of each, read against the history rule. Found by reading, not by the pattern: `(B10)` in `test_external_event.py`, "Phase-8 item 7" in `test_inject_event.py`, and the missing paths `src/substrate/types.py` in `test_event_types.py` and `substrate.api` in `test_producer_runs_from_declaration.py`.
- `grep` for `"bus.py"`, `"event.py"`, `"route.py"` in `src`, `tests`, `research`, `scripts`: one hit, line 95 of `test_errors_name_the_value.py` (card 221).
- `grep` for `__value__` in `src`, `tests`, `research`: one hit, line 93 of `test_typed_topology.py`.
- `pytest tests/kernel tests/library tests/topology`: 236 passed. `ruff check` and `ruff format --check`: clean.

## Order

- Cards with "none" run at any time, side by side. The rest run after the `core` cards that create the modules named.
- `test_no_record_site_writes_a_repr` fails from the `core` card that makes `bus.py` a package until card 221 is built: the scan reads `bus.py` from disk. Card 221 follows that card directly.
- Card 250 directly follows the `core` card that moves the `Ctx` import.

## Cross-package, for the closing cards

- `tests.kernel.robustness_topologies` is imported by the files of cards 236, 237 and 238; `tests.kernel.test_append_at_rest` by `tests/record/test_damage_inside_a_record.py:27`. Both paths change when the folders move.
- `tests/library/test_guides_import.py` line 15 finds `docs/` from `parents[2]`; at `tests/test_guides_import.py` it is `parents[1]`.
- The other files that find paths by depth (`test_failure_frames.py`, `test_resume.py`, `test_vocabulary_parity.py`, `test_typed_topology.py`) move to folders of the same depth.

## Errors imported from an old path outside `_support`

Eight files; each card changes the import to the form's home.

| Class | From | To | Cards |
| --- | --- | --- | --- |
| `RegistrationError` | `topology.registration`; `topology.definition` in 223 | `substrate.exceptions` | 212, 220, 223, 225, 235, 236, 242 |
| `RecordNotAtRestError` | `runtime.external_event` | `substrate.runtime.exceptions` | 212 |
| `ReplayError` | `record.replay` | `substrate.record.exceptions` | 220 |
| `InnerRootRequired` | `producer.embedded` | `substrate.producer.exceptions` | 247 |

## Left as they are

- Sprint and card words outside docstrings: a test name and a message in `test_budget.py` (146, 156), a message in `test_budget_wall_seconds.py` (145), a test name in `test_subscription_index.py` (61). The history rule covers module docstrings.

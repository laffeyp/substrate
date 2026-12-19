# Deck: record, cards 001–016

The group is `event/`, `record/` and the four modules at the top of `src/substrate`: 27 files. The cards are written against `c1076958`. All 27 files were read in full, and so was every file outside the group that a card changes. Cards 017–060 are unused.

## Concerns

From pass 3 of the plan, "The code inside the files" and its two tables, the parts that fall in these files:

- The error names without `Error` gain it by parallel change. Three of the nine are here.
- `verify_line` raises `TornFrameError` for a line it cannot encode.
- The loop that reads a file to its end is written once.
- The choice between an inline and a blob payload is written once. Its three copies are in `runtime/`; the run record owns the blob store and the reader of the stub, so the one form goes there.
- The rule for the kind an event type is recorded under is written once. Its two copies are in `topology/` and `producer/`; the kinds are in `event/kinds.py`, so the one form goes there.
- `Subscription` goes. It cannot go in this group; see "Cross-package".
- `SLF001`, `FBT001` and `N818` find nothing in these files.
- Every old public form is marked deprecated.

## Searches

Run from the root of the worktree at `c1076958`. `git grep -E` on this machine does not read `\b`, so `-P` is used where it matters. `rf` stands for `uv run --locked --extra dev --python 3.12 ruff check`.

### S1. Error names

`rf --isolated --target-version py312 --select N818 --output-format concise src/substrate`: nine findings. In this group:

```
src/substrate/exceptions.py:38:7: N818 Exception name `ProducerNotFound` should be named with an Error suffix
src/substrate/exceptions.py:42:7: N818 Exception name `SequenceOutOfRange` should be named with an Error suffix
src/substrate/record/exceptions.py:43:7: N818 Exception name `UnsupportedFrameVersion` should be named with an Error suffix
```

The other six are `producer/exceptions.py:10,17`, `models/exceptions.py:8,12,24` and `tools/exceptions.py:6`.

`git grep -nw` for each of the three names, outside `process/` and `docs/specs/`:

```
docs/api.md:491,499,738                                   ProducerNotFound
docs/api.md:507,515,766                                   SequenceOutOfRange
docs/api.md:774                                           UnsupportedFrameVersion
src/substrate/__init__.py:20,23,33,228,236,238
src/substrate/cli/inspect.py:11,58,70
src/substrate/conformance/record_checks.py:16,81
src/substrate/exceptions.py:38,42
src/substrate/record/__init__.py:12,55
src/substrate/record/exceptions.py:43
src/substrate/record/read_model.py:30,31,92,186
src/substrate/record/projections/provenance.py:15,36,49,65
tests/record/test_inspect.py:22,132,133,153,154
tests/record/test_record_read_model.py:23,75
tests/record/test_unsupported_frame_version.py:3,13,47,57,62,63
tests/test_exceptions.py:11,13,24,25
```

In substrate-ui at `34f3a730`: `substrate_boundary.py:110,112,148,150` and `daemon/runs/routes_records.py:160`, all through the package root.

### S2. The line that cannot be encoded

`git grep -n verify_line -- src`: defined at `framing.py:53`; called at `framing.py:74,113` and `record_reader.py:84,101,187,230,276,299`. Every caller catches `TornFrameError` and `CRCMismatchError`.

A probe typed for the purpose called `json.loads` and `rfc8785.dumps` on five small values. A lone surrogate in a value raises `CanonicalizationError`, in a key `UnicodeEncodeError`; an integer or a float out of range raises a subclass of `CanonicalizationError` there, and `NonCanonicalValueError` from `to_canonical_builtins` before it.

### S3. The reading loop

`git grep -nP 'os\.read\(' -- src/substrate`: `record/utils.py:14`, `record_reader.py:40` and `record_reader.py:268`. The last reads backwards in blocks and is another job.

### S4. The choice between inline and blob

`git grep -nE 'nbytes (<=|>) ' -- src/substrate`: `external_event.py:141`, `payload_resolution.py:147`, `producer_input.py:43`.

`git grep -nP 'BLOB_THRESHOLD_BYTES' -- src tests`: defined at `payload_resolution.py:22`; imported by `src/substrate/__init__.py:12`, `runtime/__init__.py:8`, `external_event.py:33`, `producer_input.py:16`, four tests in `tests/record/` (`test_blob_claim_check.py:13`, `test_record_integrity.py:29`, `test_record_read_model.py:17`, `test_replay.py:16`) and four in `tests/runtime/` (`robustness_topologies.py:11`, `test_append_at_rest.py:14`, `test_robustness_ingestion.py:7`, `test_robustness_storage_and_cooldown.py:7`).

### S5. The recorded kind

`git grep -nP '_wire_kind|_inner_kind' -- src/substrate`: `embedded.py:43,63`; `topology/definition.py:159,173,179`.

### S6. `Subscription`

`git grep -nP '\bSubscription\b' -- src tests`, outside this group: `examples/spec_references/pipeline.py`, `runtime/subscription_index.py`, `topology/definition.py`, `topology/registration.py`, `view/definition.py`, `view/standard.py`, and seven files of `tests/`. In this group: `event/event.py:34`, `event/__init__.py:5,73`, `src/substrate/__init__.py:14,205`, and `provenance.py:52`, which reads a View's. In substrate-ui: `substrate_boundary.py:16`.

### S7. Private access and flags

`rf --select SLF001,FBT001 --output-format concise src/substrate`: none of the 72 findings is in this group.

### Found by reading

- `verify_line` also fails on a surrogate in a key, with an error that is not a `CanonicalizationError` (S2). Card 004 covers it.
- `docs/api.md`, the entry `TornFrameError`, describes what card 004 changes. Card 015.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 001 | shared-errors-end-in-error | add | `exceptions.py`, `tests/test_exceptions.py` | none |
| 002 | frame-version-error-ends-in-error | add | `record/exceptions.py`, `tests/record/test_unsupported_frame_version.py` | none |
| 003 | readers-raise-the-renamed-errors | finish | `record/read_model.py`, `record/projections/provenance.py` | 001, 002 |
| 004 | a-line-that-cannot-be-encoded-is-torn | finish | `record/framing.py`, `tests/record/test_framing.py` | none |
| 005 | one-loop-reads-a-file-to-its-end | finish | `record/record_reader.py` | none |
| 006 | the-record-writer-offloads | add | `record/record_writer.py`, `tests/record/test_record_writer.py` | none |
| 007 | event-payloads-use-offload | fold | `runtime/payload_resolution.py` | 006 |
| 008 | inputs-and-outside-events-use-offload | fold | `runtime/producer_input.py`, `runtime/external_event.py` | 006, 007 |
| 009 | recorded-kind | add | `event/kinds.py`, `tests/event/test_kinds.py` (new) | none |
| 010 | topology-and-embedded-use-recorded-kind | fold | `topology/definition.py`, `producer/embedded.py` | 009 |
| 011 | event-and-record-faces | finish | `event/__init__.py`, `record/__init__.py` | 002, 006, 009 |
| 012 | inspect-and-read-model-tests | retarget | `tests/record/test_inspect.py`, `tests/record/test_record_read_model.py` | 001, 006 |
| 013 | blob-and-replay-tests-threshold-import | retarget | `tests/record/test_blob_claim_check.py`, `tests/record/test_replay.py` | 006 |
| 014 | record-integrity-test-threshold-import | retarget | `tests/record/test_record_integrity.py` | 006, 012, 013 |
| 015 | public-api-names-the-renamed-errors | finish | `src/substrate/__init__.py`, `docs/api.md` | 001, 002, 006 |
| 016 | n818-is-on-for-the-shared-and-record-errors | finish | `pyproject.toml` | 001, 002 |

Build order: the order of the numbers. No file is changed by two cards of this deck. No card changes a run record.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `exceptions.py:38,42`; `tests/test_exceptions.py` | 001 |
| S1 `record/exceptions.py:43`; `test_unsupported_frame_version.py` | 002 |
| S1 `read_model.py`, `provenance.py` | 003 |
| S1 `record/__init__.py` | 011 |
| S1 `test_inspect.py`, `test_record_read_model.py` | 012 |
| S1 `src/substrate/__init__.py`, `docs/api.md` | 015 |
| S1 the two ignores at `pyproject.toml:182,183` | 016 |
| S1 `cli/inspect.py`, `conformance/record_checks.py` | group `callers` |
| S2 `framing.py:53–65` | 004 |
| S3 `record_reader.py:38–43` | 005 |
| S4 the one form | 006 |
| S4 `payload_resolution.py:22,147` | 007 |
| S4 `producer_input.py:43`, `external_event.py:141` | 008 |
| S4 the imports in `tests/record/` | 012, 013, 014 |
| S4 the import in `src/substrate/__init__.py` | 015 |
| S4 `runtime/__init__.py:8,20` and the imports in `tests/runtime/` | group `run` |
| S5 the one form | 009 |
| S5 both copies | 010 |
| S6 | no card here; see "Cross-package" |

## Every file of the group

| File | Cards |
| --- | --- |
| `src/substrate/__init__.py` | 015 |
| `src/substrate/encoding.py` | needs none |
| `src/substrate/event/__init__.py` | 011 |
| `src/substrate/event/event.py` | none here; `Subscription` goes after the other groups |
| `src/substrate/event/kinds.py` | 009 |
| `src/substrate/event/lifecycle.py` | needs none |
| `src/substrate/exceptions.py` | 001 |
| `src/substrate/record/__init__.py` | 011 |
| `src/substrate/record/blobstore.py` | needs none |
| `src/substrate/record/exceptions.py` | 002 |
| `src/substrate/record/framing.py` | 004 |
| `src/substrate/record/inputs.py` | needs none |
| `src/substrate/record/live.py` | needs none |
| `src/substrate/record/locking.py` | needs none |
| `src/substrate/record/projections/__init__.py` | needs none |
| `src/substrate/record/projections/divergence.py` | needs none |
| `src/substrate/record/projections/graph.py` | none here; `run` moves `RunStatus` |
| `src/substrate/record/projections/narration.py` | needs none |
| `src/substrate/record/projections/provenance.py` | 003; then the group that changes the View |
| `src/substrate/record/projections/summary.py` | needs none |
| `src/substrate/record/read_model.py` | 003 |
| `src/substrate/record/record_reader.py` | 005 |
| `src/substrate/record/record_writer.py` | 006 |
| `src/substrate/record/replay.py` | needs none |
| `src/substrate/record/sidecar.py` | needs none |
| `src/substrate/record/utils.py` | needs none; card 005 calls its `read_all` |
| `src/substrate/utils.py` | needs none |

"Needs none" means that the file holds no instance of a concern above and names nothing the plan's pass 3 changes. It does not mean that the file meets every one of rules 11 to 20; the next section lists where it does not.

## Breaks of rules 11 to 20 that no card mends

The plan says each rule lands in the pass that already rewrites the code it speaks to, and names the places pass 3 rewrites. The places below are not among them, so no card was written. No later pass names them either.

| Place | What is there | Rule |
| --- | --- | --- |
| `record/projections/graph.py:119–216`, `run_graph` | folds the events, then builds and sorts the instances and the status, in 98 lines | 14 |
| `record/record_reader.py:160–252`, `_read_record_raw` and `read_range` | each writes out the check of a sealed segment's lines | 12, 14 |
| `record/replay.py:141–195`, `replay` | a chain of tests on the level, each building its own `ReplayResult` | 13, 14 |
| `record/projections/divergence.py:39–137`, `first_divergence` and `all_divergences` | the frames only one record has are handled twice, once for each side | 12, 14 |
| `blobstore.py:54`, `live.py:37`, `record_reader.py:35,74,108,259` | the same expression for the flags that refuse a symbolic link | 12 |
| `record_writer.py:93` | an unreadable manifest is taken as none, with no word of it | 19 |
| `record_reader.py:214` | the same, when `read_range` looks for the bounds of the segments | 19 |
| `replay.py:126` | the same, when the replay ceiling is read | 19 |
| `record_writer.py:140` | a failed close after a failed fsync is dropped; the fsync error is raised | 19 |
| `record/projections/summary.py:17`, `run_name` | catches every error and answers `None` | 19 |

## A fault outside the cards

`try_canonical` in `encoding.py:126` is documented at line 129 as the writer's boundary, "any value, never a crash". Two probes show it is not, for a lone surrogate:

- `try_canonical({"\ud800": 1})` raises `UnicodeEncodeError`.
- `try_canonical("\ud800")` answers `ok=False`, but its `raw` still holds the surrogate, and `canonical_bytes("\ud800")` raises. The `ProducerEmittedInvalidEvent` that carries `raw` therefore has no canonical bytes either.

The comment at line 144, "the whitelist guarantees encodability", is wrong for the same reason. Mending it changes what a record holds for such an event, and the plan does not name it.

## Cross-package

Files outside the group that a card changes. The group that owns each quotes it as the card leaves it:

| File | Card | Group |
| --- | --- | --- |
| `runtime/payload_resolution.py` | 007 | run |
| `runtime/producer_input.py`, `runtime/external_event.py` | 008 | run |
| `topology/definition.py` | 010 | run |
| `producer/embedded.py` | 010 | parts |
| `docs/api.md` | 015 | callers |
| `tests/test_exceptions.py`, `tests/record/test_unsupported_frame_version.py`, `tests/record/test_inspect.py`, `tests/record/test_record_read_model.py` | 001, 002, 012 | listed under `callers`; carded here, since a test goes with the files it covers |
| `pyproject.toml` | 016 | in no group's list |

Lines of the group that name something another group changes:

- **`Subscription`**: `event/event.py:32–45` with its `NOTE` (comment 7), the docstring at `event/event.py:3`, `event/__init__.py:3,5,73`, `src/substrate/__init__.py:14,205`, `docs/api.md:678–684` and `tests/event/test_event_types.py:3,8,48–52`. They change after `parts`, `run` and `callers` have moved their own files off it. The plan's table removes the class in pass 3, but `substrate_boundary.py:16` in substrate-ui imports it from `substrate.event`, and the plan keeps every path substrate-ui imports until pass 5. So in pass 3 it can be marked deprecated and left unused; pass 6 does not name it in its list of removals.
- **The View**: `provenance.py:16` imports `ViewShape` from `view.definition`, and lines 44 and 52–58 fold events into it by its `subscription`.
- **The run's status**: `graph.py:27` imports `RunStatus` from `runtime.run_result`.
- **The package root**: `src/substrate/__init__.py` names `Registration`, `Budget`, `Cap`, `Fragment`, `TopologyBuilder`, `Runtime`, `ExternalEvent` and the names of `producer/embedded.py`.

For the cards that close the pass:

- `process/WORKING_AGREEMENT.md`: row 115 gives `BLOB_THRESHOLD_BYTES` to `runtime/payload_resolution.py`; it is in `record/record_writer.py` after 006. Row 116 gains `recorded_kind`. Row 117 names `_wire_kind`, which goes in 010. Row 130 says `payload_resolution.py` writes oversized payloads to the blob store; the writer decides after 006.
- The import-linter contract that keeps file, network and clock modules out of the declaring parts: `substrate.event` can be one of its sources today. `git grep -nP '^(import|from) (os|io|socket|pathlib|time|datetime|json|asyncio)'` finds nothing in `event/`.

## Settlements

- **An old error name is a plain alias, and `docs/api.md` marks it deprecated.** `ProducerNotFound = ProducerNotFoundError`, and the entry reads "A deprecated alias of `ProducerNotFoundError`." Ground: plan, parallel change, and the gate, "every old form is marked deprecated"; practice, CPython's documentation of `socket.timeout`, "A deprecated alias of `TimeoutError`". An alias is the same class, so code that catches either name catches the error. It gives no warning at run time. The groups that rename the other six names can do the same.
- **`RecordWriter.offload`** is the one choice between a frame and a blob. Ground: rule 11; the record owns the blob store and reads the stub. It returns the stub or `None`, because a `TriggerFired` records an input and a stub under two keys.
- **`BLOB_THRESHOLD_BYTES`** goes with it to `record/record_writer.py`. Ground: rule 7, a constant lives in the module it configures. The old path keeps giving it.
- **`recorded_kind`** is in `event/kinds.py`. Ground: `FORM-substrate.md` on `is_reserved`, "which kinds are reserved is knowledge about event kinds, and one module holds it".
- **`verify_line` names the three errors** the encoder raises, and does not catch their common base `ValueError`. Ground: rule 19.
- **Tests.** No test is removed. Two in `test_inspect.py` use `pytest.raises` in place of `try` and `AssertionError`; one in `test_unsupported_frame_version.py` gets a name that says what it now checks.

## Checks made

- Every old block was compared with its file in memory: each occurs once, at the line the card gives.
- The new Python blocks that parse alone were given to `ruff format` on standard input. The only difference is in card 006's block of two methods, which the tool spaces as functions when they stand outside their class. No new line is over 100 columns.
- The tests the cards run pass today with the rest of their folders: `tests/test_exceptions.py`, `tests/test_public_api.py`, `tests/test_structure.py`, `tests/event`, `tests/record`, `tests/topology`, `tests/producer`, `tests/runtime`, `tests/conformance` and `tests/cli` gave 664 passed and 1 skipped.
- Probes on small files typed for the purpose: what `rfc8785` raises (S2), what `try_canonical` does with a surrogate, that `ruff` and `mypy --strict` accept the alias, and that pytest takes the views of a dict in `parametrize`.

No card was applied to any tree, so the new code has not been run.

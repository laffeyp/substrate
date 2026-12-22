# Deck: tests-other, cards 081–130

The group is the 27 files `CHUNKS.md` lists under "tests-other", all in substrate. The cards are written against substrate `28293b028699a7db3a0574d8cacfc354aff6256b` and substrate-ui `f188eacc`. Cards of this block that remain unused stay unused.

## Pass 6 concerns (from the plan)

- Delete every form deprecated in pass 3 (`runtime/`, part `definition.py` paths, `topology/builder.py`, `producer/embedded.py`, and the rest of the 14 modules in `CHUNKS.md`).
- Remove leftover re-exports and names without `Error`, `Fragment`, `Topology.external`, `Topology.baseline` on the type, `resume_event=` and `append_at_rest`, and the rest of the pass-6 table in `PLAN-2026-12-16-refactor-direction-r4.md`.
- Tests that exist only to name a deleted path may go (C12); every other test stays.

## Inventory (A)

**A2 — searches at commit `28293b028699a7db3a0574d8cacfc354aff6256b`**

```bash
git grep -nE 'substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- <27 paths>
git grep -nE 'TopologyBuilder|append_at_rest|resume_event=|from substrate import.*Fragment' -- <27 paths>
git grep -n 'external=' -- <27 paths>
```

**A3 — instances in this group**

| Path | Line | What |
| --- | --- | --- |
| `tests/producer/test_composition.py` | 18 | `from substrate.producer.embedded import Embedded, EmbeddedInput, EmbeddedSubstrate` |
| `tests/producer/test_producer_runs_from_declaration.py` | 11 | `from substrate.producer.definition import ProducerFactory` |
| `tests/record/projections/test_summary.py` | 10–14 | `producer.definition`, `runtime.execution`, `topology.definition` |
| `tests/record/test_attach.py` | 13–16 | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/record/test_blob_claim_check.py` | 10, 17–18, 89, 103 | `runtime.execution`, `topology.definition`; `external=`; `resume_event=` |
| `tests/record/test_damage_inside_a_record.py` | 18, 29, 107, 119 | `append_at_rest`, `runtime.execution`, `resume_event=` |
| `tests/record/test_inspect.py` | 13, 25–26 | `runtime.execution`, `topology.definition` |
| `tests/record/test_read_first_envelope.py` | 11–14 | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/record/test_read_last_envelope.py` | 14–17 | same pattern |
| `tests/record/test_record_comparator.py` | 12 | `runtime.execution` |
| `tests/record/test_record_integrity.py` | 24, 31–33, 69, 76 | `runtime.execution`, `run_result`, `topology.definition`, `producer.definition`; `external=`; `resume_event=` |
| `tests/record/test_record_read_model.py` | 10, 18–19 | `runtime.execution`, `topology.definition` |
| `tests/record/test_record_runs.py` | 16, 66, 70 | `runtime.execution`, `resume_event=` |
| `tests/record/test_replay.py` | 11, 17–18 | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/record/test_runs_on_a_record.py` | 12–17, 32, 40, 42 | `append_at_rest`, `run_result`, `runtime.execution`, `resume_event=` |
| `tests/record/test_sidecar.py` | 11, 14–15 | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/record/test_topology_manifest.py` | 13 | `runtime.execution` |
| `tests/substrate_language_models/test_metering.py` | 10, 13–14 | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/test_exceptions.py` | 7–18, 37–46 | imports and tests of `ProducerNotFound`, `SequenceOutOfRange` without `Error` |
| `tests/topology/test_builder_equivalence.py` | whole file | `TopologyBuilder`, `set_baseline`, `add_external` |
| `tests/topology/test_typed_topology.py` | 23, 172–173, 185–190, 249, 265–266 | `Fragment`, `as_fragment`, `external=`, `baseline` field assertion |
| `tests/topology/test_composition.py` | 119, 124 | `baseline=` on a namespaced topology assertion |

**A4 — no extra instances beyond the searches**

**A5 — order:** `tests/support/pause_resume.py` (cross-package, record tests depend on it) before record tests that call `resume_event=`; import-only retargets before files that only need imports; `test_builder_equivalence.py` remove after src deletes `TopologyBuilder`; `test_composition.py` (producer) after src deletes `embedded.py`.

**A6 — Cross-package**

| File outside group | Why this group touches it |
| --- | --- |
| `tests/support/pause_resume.py` | Record and runtime tests import it; pass 6 removes `Topology.external` and `Runtime.resume(..., resume_event=)`; the fixture must use `input_producer` and callers must use `resume_with` before those APIs are gone (card 081). |
| `tests/record/record_topologies.py` | Not on the CHUNKS list; unchanged unless a record test imports from it after edits (none planned). |

**G0 — files on the list with no deprecated import or API at the inventory commit**

| File | Ground |
| --- | --- |
| `tests/event/test_lifecycle_structs.py` | Imports only `substrate.event.lifecycle` and related current paths. |
| `tests/producer/test_exceptions.py` | Imports only `substrate.producer.exceptions`. |
| `tests/record/test_unsupported_frame_version.py` | No match on deprecated module grep. |
| `tests/substrate_language_models/test_exceptions.py` | No deprecated substrate import. |
| `tests/substrate_tools/test_exceptions.py` | No deprecated substrate import. |

## Coverage

| Instance | Card |
| --- | --- |
| `pause_resume` fixture | 081 |
| `test_builder_equivalence.py` | 082 |
| `test_exceptions.py` old error names | 083 |
| `test_producer_runs_from_declaration.py` ProducerFactory | 084 |
| import retarget batch (11 files) | 085 |
| `test_record_runs.py` resume | 086 |
| `test_runs_on_a_record.py` | 087 |
| `test_damage_inside_a_record.py` | 088 |
| `test_record_integrity.py` | 089 |
| `test_blob_claim_check.py` | 090 |
| `tests/producer/test_composition.py` | 091, 092 |
| `tests/topology/test_typed_topology.py` | 093, 094 |
| `tests/topology/test_composition.py` baseline | 095 |
| G0 files | none |

## Card table

| NNN | slug | kind | files | prerequisites |
| --- | --- | --- | --- | --- |
| 081 | pause-resume-uses-input-producer | finish | `tests/support/pause_resume.py` | src pass-6 removes `Topology.external` (001–040) |
| 082 | builder-equivalence-goes | remove | `tests/topology/test_builder_equivalence.py` | src removes `TopologyBuilder` |
| 083 | exception-tests-drop-old-aliases | finish | `tests/test_exceptions.py` | src removes alias exports from `exceptions.py` |
| 084 | producer-runs-from-declaration-retarget | finish | `tests/producer/test_producer_runs_from_declaration.py` | src removes `producer/definition.py` |
| 085 | record-tests-retarget-imports | retarget | 11 files (see card) | src removes `runtime/`, `topology/definition.py`, `producer/definition.py` |
| 086 | record-runs-resume-with | finish | `tests/record/test_record_runs.py` | 081 |
| 087 | runs-on-a-record-at-rest | finish | `tests/record/test_runs_on_a_record.py` | 081 |
| 088 | damage-inside-resume-at-rest | finish | `tests/record/test_damage_inside_a_record.py` | 081 |
| 089 | record-integrity-outside-input | finish | `tests/record/test_record_integrity.py` | 081 |
| 090 | blob-claim-check-outside-input | finish | `tests/record/test_blob_claim_check.py` | 081 |
| 091 | composition-uses-topology-producer | fold | `tests/producer/test_composition.py` | src removes `embedded.py`; 085 pattern |
| 092 | composition-topology-producer-rest | fold | `tests/producer/test_composition.py` | 091 |
| 093 | typed-topology-drops-fragment | finish | `tests/topology/test_typed_topology.py` | src removes `Fragment`, `external`, `baseline` field |
| 094 | typed-topology-includes-not-external | finish | `tests/topology/test_typed_topology.py` | 093 |
| 095 | composition-namespaced-without-baseline | finish | `tests/topology/test_composition.py` | src removes `Topology.baseline` |

## Gaps filled

| Gap | Ground |
| --- | --- |
| `tests/support/pause_resume.py` not on CHUNKS | Record tests in this group import it and cannot migrate off `resume_event=` without updating the fixture first (A6; rule 12: follow `tests/substrate_command_line/test_resume.py` and `tests/topology/test_at_rest.py`). |
| `ProducerFactory` test removed when `definition.py` goes | C12: the test names the alias defined only in `producer/definition.py`. |
| `test_builder_equivalence.py` removed | C12: the file exists only for `TopologyBuilder`, deleted in pass 6. |

## Probe

None.

## S5 — overflow G0 rows (cards 251–260), read at `db1892db1f76cb397cc3a97f2e3fb6ec9765bb17`

The first inventory listed five files as G0 because deprecated *module-path* greps found nothing. A full read found parallel-change *alias* tests and `RunStarted.baseline` fixtures the greps did not cover. None of the five stay observation-only; cards 251–255 carry the changes. Numbers 256–260 stay unused in this overflow.

### S5 inventory (A)

**A2 — at commit `db1892db1f76cb397cc3a97f2e3fb6ec9765bb17`**

```bash
git grep -nE 'substrate\.(runtime|predicate\.definition|producer\.(definition|embedded|failure)|topology\.(builder|definition)|trigger\.definition|view\.definition)' -- tests/event/test_lifecycle_structs.py tests/producer/test_exceptions.py tests/record/test_unsupported_frame_version.py tests/substrate_language_models/test_exceptions.py tests/substrate_tools/test_exceptions.py
git grep -nE 'TopologyBuilder|append_at_rest|resume_event=|from substrate import.*Fragment' -- tests/event/test_lifecycle_structs.py tests/producer/test_exceptions.py tests/record/test_unsupported_frame_version.py tests/substrate_language_models/test_exceptions.py tests/substrate_tools/test_exceptions.py
git grep -n 'external=' -- tests/event/test_lifecycle_structs.py tests/producer/test_exceptions.py tests/record/test_unsupported_frame_version.py tests/substrate_language_models/test_exceptions.py tests/substrate_tools/test_exceptions.py
git grep -nE 'EmbeddedRunFailed[^E]|InnerRootRequired[^E]|UnsupportedFrameVersion[^E]|ToolCancelled[^E]|IntrospectionUnavailable[^E]|ContextLengthUnknown[^E]|ProviderRateLimited[^E]' -- tests/event/test_lifecycle_structs.py tests/producer/test_exceptions.py tests/record/test_unsupported_frame_version.py tests/substrate_language_models/test_exceptions.py tests/substrate_tools/test_exceptions.py
git grep -n baseline -- tests/event/test_lifecycle_structs.py tests/record/test_unsupported_frame_version.py
```

**A3 — instances (alias and baseline, not module-path)**

| Path | Line / scope | What |
| --- | --- | --- |
| `tests/event/test_lifecycle_structs.py` | `_manifest()` | `"baseline": None` on `RunStarted` fixtures |
| `tests/producer/test_exceptions.py` | whole file | `pytest.raises(EmbeddedRunFailed)` and `InnerRootRequired` |
| `tests/record/test_unsupported_frame_version.py` | 8, 53–55, 31, 68 | `import substrate`; `UnsupportedFrameVersion` alias test; `baseline` in fixtures |
| `tests/substrate_language_models/test_exceptions.py` | whole file | parametrized old names without `Error` |
| `tests/substrate_tools/test_exceptions.py` | whole file | `pytest.raises(ToolCancelled)` |

**A4 — how found:** full file read after G0 row; not found by module-path greps alone.

**A5 — order:** cards 251 and 253 after src 008; 252 after 003; 253 after 002/011/013; 254 after 004–005; 255 after 007.

**A6 — Cross-package:** none for these five files.

### S5 coverage

| File / instance | Card |
| --- | --- |
| `test_lifecycle_structs.py` `RunStarted.baseline` | 251 |
| `test_producer/test_exceptions.py` | 252 |
| `test_unsupported_frame_version.py` alias + baseline | 253 |
| `test_substrate_language_models/test_exceptions.py` | 254 |
| `test_substrate_tools/test_exceptions.py` | 255 |

### S5 card table

| NNN | slug | kind | files | prerequisites |
| --- | --- | --- | --- | --- |
| 251 | lifecycle-structs-without-baseline | finish | `tests/event/test_lifecycle_structs.py` | src 008 |
| 252 | producer-exception-alias-tests-go | remove | `tests/producer/test_exceptions.py` | src 003 |
| 253 | unsupported-frame-version-without-alias | finish | `tests/record/test_unsupported_frame_version.py` | src 002, 008, 011, 013 |
| 254 | language-models-exception-alias-tests-go | remove | `tests/substrate_language_models/test_exceptions.py` | src 004, 005 |
| 255 | tools-exception-alias-tests-go | remove | `tests/substrate_tools/test_exceptions.py` | src 007 |

### S5 gaps filled

| Gap | Ground |
| --- | --- |
| G0 rows assumed import-path grep was enough | A full read (K4) shows alias-contract tests and `RunStarted.baseline` fixtures; pattern card 083 and remove card 082. |
| Card 008 runs `test_lifecycle_structs.py` | Card 251 must build after 008 so that pytest line exits 0. |

## S4 — overflow (cards 261–264), coverage R2

Not on `CHUNKS.md`. Coverage found live callers after src 009, 010, and 020. Numbers 256–260 stay unused.

### S4 inventory

Tree: substrate `43060ff2` (source same as `28293b02`).

| Path | Line | What | Card |
| --- | --- | --- | --- |
| `tests/topology/test_describe.py` | 18, 106 | `from substrate.producer.embedded import Embedded`; `Embedded.of(...)` | 261 |
| `src/substrate_command_line/resume.py` | 16, 42, 52–53 | `Runtime`; `resume(topology, resume_event=given)`; deprecated-form help | 262 |
| `tests/substrate_command_line/test_resume.py` | 32–33, 57 | `approval_event()`; parametrize includes that factory | 263 |
| `tests/substrate_command_line/test_validate.py` | 34–48, 83 | `external=external`; `with_an_external_event` | 264 |

Commands (all exit 0 today):

```text
git grep -n 'from substrate.producer.embedded import Embedded' -- tests/topology/test_describe.py
git grep -n 'resume_event=' -- src/substrate_command_line/resume.py
git grep -n approval_event -- tests/substrate_command_line/test_resume.py
git grep -n 'external=external' -- tests/substrate_command_line/test_validate.py
```

### S4 card table

| NNN | slug | kind | files | prerequisites |
| --- | --- | --- | --- | --- |
| 261 | describe-uses-topology-producer | fold | `tests/topology/test_describe.py` | src 020; pattern 091 |
| 262 | resume-cli-takes-only-initial | finish | `src/substrate_command_line/resume.py` | src 010 |
| 263 | resume-cli-tests-drop-approval-event | finish | `tests/substrate_command_line/test_resume.py` | 262 |
| 264 | validate-tests-drop-external | finish | `tests/substrate_command_line/test_validate.py` | src 009 |

### S4 gaps filled

| Gap | Ground |
| --- | --- |
| Four files missed by S0 module-path greps over CHUNKS paths | Coverage R2 independent search; Fowler Remove Dead Code: search for callers, then delete. |
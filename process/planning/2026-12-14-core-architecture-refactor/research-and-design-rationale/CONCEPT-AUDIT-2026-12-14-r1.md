# Concept audit — the existing core implementation specification

2026-12-14. Scope: grammar r2, integrated FINAL r2, exact API/file/symbol target, and implementation cards, checked against the relevant current source. This is the bounded corrective pass requested by the Architect, not a restart of planning. Integrated replacements are edition 3; previous editions remain evidence of what was reviewed then.

## Named mistakes and corrections

| Finding | Named mistake | What actually exists | Integrated correction |
|---|---|---|---|
| Frame | Reification / concept inflation; equivocation | An Event, or its canonical JSON bytes with checksum/newline | Event for the fact, encoded event for stored bytes. event_encoding.py with encode_event/decode_event. No Frame object. |
| Envelope | Redundant representation; underdefined boundary | The same event metadata rendered for storage, with canonical payload or blob reference | History accepts the actual Event; codec derives the exact stored fields. No arbitrary mapping append/from_envelope or second independently composed fact. |
| ControlEvent | Category error | A pending lifecycle payload, without accepted sequence or event metadata | LifecycleEmission parallels ProducerEmission; process_admission accepts pending values. Only Bus acceptance creates an Event. |
| Sealed input | Misleading guarantee; equivocation | Canonical bytes and an isolated private decoded input, which its Producer may mutate | Say input preparation, canonical bytes and private copy isolation. Keep sealed segments only for immutable closed storage files. |
| Producer invocation / ProducerRef | Object/reference conflation | One actual Producer execution versus data identifying it | Separate ontology entries. Invocation protocol describes the same execution object; ProducerRef is a value, not a task. |
| Run is framing | Equivocation | One execution associated with run identity, events and invocation identities | Describe the execution directly; no disk-encoding meaning or added Run wrapper. |
| Fingerprint | Inflated evidentiary claim | Qualified name, author-supplied version and optional source hash | ProducerCodeMetadata; no claim to prove identity, determinism or equivalent behavior. Historical serialized fingerprint key is explicitly a spelling, not another concept. |
| Immutable Event | Overstated guarantee | Fixed metadata, independently captured payload/recorded bytes, and a read-only callback payload contract | State what is actually enforced. Frozen dataclass/Struct does not establish deep immutability of nested collections. |
| The manifest | Ambiguous referent | Recorded topology description versus advisory segment index | Qualify each by purpose; neither is an executable alternative topology. |
| As-of-N snapshot | Reification when no snapshot is created | Synchronous component state after processing event N | Describe that observation point directly; retain actual copied policy observations only where copies are required. |

The source-grounded storage assessment records the two direct encoding probes. Actual bus.py constructs stored metadata separately from Event; event.py accepts arbitrary dictionary fields/coercions; framing.py verifies encoding integrity rather than event validity. These findings substantiate the target correction, without claiming ordinary Bus execution necessarily emits malformed history.

## Distinctions that remain useful

Names are not removed just because they are supporting details. Slot is real staged state. ProducerInvocation is one real execution. ResumeCondition is a policy value referring to an actual Producer/schema. CanonicalValue describes JSON-compatible data. BlobRef identifies externalized bytes. Component protocols express interfaces of existing objects; they create no second objects. Queue entries are pending values. History readers/writers/codecs perform concrete storage operations beneath Bus authority. None should be described as an additional topology primitive.

The same scrutiny applies to removal: a second cached Record facade is unnecessary if BusHistory supplies those reads/projections. A distinct file-writing helper is useful because byte writing, fsync and crash recovery are actual operations. Preserve useful storage behavior while removing duplicate public representation and misleading names.

## Acceptance for this correction

- Readable and structured grammar agree on each concept's category and relationship.
- Public APIs do not accept arbitrary dictionaries where actual Event is required.
- Target filenames, symbols and errors describe event encoding, not Frame machinery.
- Source-side old names remain only as provenance, historical compatibility spellings or explicit removal assertions; do not rewrite old source inventories to pretend the old code never existed.
- Owning cards contain exact revised signatures, storage constraints and tests, with no additional planning corpus required by builders.
- Source/schema/static checks establish planning consistency only. Runtime mutation, persistence, partial-write, ordering and recovery behavior remain explicit implementation acceptance obligations.
- Independent final review assesses the integrated corrected set, not merely this findings list.

## Reusable check

For every named thing: identify its actual value, state, operation or component; locate its owner; distinguish it from references and serialized representations; state its real guarantee; then compare prose, API and code. Retain names that explain a real distinction. Replace names that manufacture one. A consistent grammar can still describe the wrong model, so grammar consistency alone is insufficient.

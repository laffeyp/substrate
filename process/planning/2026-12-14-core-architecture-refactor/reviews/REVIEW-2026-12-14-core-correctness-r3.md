# Independent correctness review — complete edition 3

**Verdict: PASS for the corrected implementation specification and builder handoff.** This is approval of the documented target, not an implementation or runtime acceptance result. No unresolved correctness blocker remains in this review's scope.

Reviewed by concept_audit on 2026-12-14: readable/structured grammar-r3 and conditional schemas, FINAL edition 3, canonical API and file/symbol ledgers, BREAKDOWN edition 3, and all seventeen implementation cards. Compared changed instructions against the preserved r2 set; inspected the relevant current Event/Bus/history encoder, reader, writer and execution-state source. The review concerns the actual concepts, contracts and refactor correctness, not compliance with a naming checker.

## Concept audit conclusions

The corrected grammar does not make Frame or Envelope into a domain component. An Event remains the fact; an encoded event is its canonical JSON/checksum/newline representation. Pending ProducerEmission and LifecycleEmission are correctly distinguished from accepted Events. Run identifies an execution; ProducerRef identifies an invocation without being that execution. ProducerCodeMetadata describes reported code metadata without claiming proven behavioral identity. Input copy isolation allows private mutation. Event metadata and stored bytes are distinguished from the read-only contract on nested callback payloads; shallow frozen objects are no longer claimed to enforce deep immutability.

RunPhase, RunStatus and ResourceState are useful distinct values on existing execution: live computation, observed history/result and resource lifetime. Component Protocols describe the same supplied concrete objects and do not manufacture duplicate representations. A recorded topology description is evidence; an advisory segment manifest is an index. Neither substitutes for a Topology. Registration, Fragment and displaced semantic supervisors remain absent.

## Storage and execution contracts

Bus assigns Event metadata once. BusHistory receives that actual Event; codec operations derive its stored payload specialization. The generic mapping append/from_envelope entry points are removed. Canonical reads do not pretend to be typed application payloads: explicit schema/version validation restores those types. History reads return independent values, preserve historical lifecycle versions, and do not become application input. Public inspection does not export writer activation as an input capability.

Event encoding retains canonical checksum bytes, newline boundaries, size limits, blob integrity, fsync policy and recovery responsibilities. It removes the hidden byte-splice preconditions. The specification distinguishes syntactic interruption/checksum failure from complete but semantically invalid stored data, so recovery cannot silently truncate the latter. Complete writes, failure stopping, sequence advancement and read-only follower responsibilities are explicit. There is no replacement Frame/StoredEvent wrapper or second Record facade.

Reviewed the following findings through correction and recheck:

- HistoryWriter and BusHistory now have exact construction signatures and effective defaults; BusHistory construction performs no IO, and activation follows exclusive execution ownership.
- Decoding requires exact canonical bytes, not just a CRC recomputed from parsed values. CRC-valid alternate whitespace/key ordering/number spelling is invalid data, not recoverable tail interruption.
- Duplicate JSON keys and malformed checksum representations have explicit invalid-data classification, preventing a builder from treating them as truncatable encoding failure.
- An application payload with the reserved outer `$blob`/`bytes` root shape is always offloaded. Hydration resolves exactly one outer reference, preserving arbitrary application data without recursively interpreting it as storage machinery.
- Target names, exact signatures, error categories and storage acceptance obligations are propagated into CR-010/020/040/081, with schema-specific work in CR-021 and negative typing in CR-082. The cards contain their required constraints rather than requiring a builder to reconstruct them from the research corpus.

The existing computation contracts remain intact: actual Producer application input, direct Runtime execution of the complete Topology, ordered Bus reactions, named policy/cancellation corrections, input isolation, explicit pause/resume provenance and historical-data interpretation. Unsupported WallClock scheduling and replay3b are not smuggled into this correction.

## Independent checks and limits

Executed the schema example validator with the ephemeral jsonschema environment: meta-schema valid, **145/145 cases passed**. Executed the inventory verifier: **62 current core sources, 342 source declarations, 153 target files, 341 target declarations**. Executed the card verifier: **17 cards, 160 scope rows and 129 owned API declarations checked**. All three commands exited 0. Inspected the positive/negative typing evidence; these are static feasibility checks.

No production runtime was executed by this review. Schema examples do not establish byte encoding, callback mutation behavior, partial-write handling, recovery, ordering, provenance or durability. Those remain explicit implementation witnesses in the cards. Prior @1 data is not retrospectively asserted to obey @2 semantics. This review authorizes use of the coherent target; it does not assert downstream compatibility or a completed refactor.

# Bus history, stored events and frames — source-grounded assessment

2026-12-14. Current investigation following the Architect's challenge to the record/frame abstractions. Production unchanged. This reopens the storage boundary of the reviewed r2 target; it does not assert that the previous review covered this newly identified gap.

## What these words actually denote

An **Event** is the ordered fact: sequence number, kind, schema identity, producer reference, timestamp and payload. This is part of Substrate's computation.

An **envelope** in current code is the dictionary holding those same named fields for serialization. It is not another computational entity. Current Event.from_envelope reconstructs an Event from it. A durable representation is necessary because a typed Python payload cannot itself be written to disk, and large payloads may be replaced with blob references. That necessity does not justify arbitrary dictionaries or independently authored duplicate metadata.

A **frame** is that stored event encoded as one canonical JSON object with a CRC32 field and a terminating newline. It is a storage format, not another topology element, an execution step, a task or a snapshot of all state. One recorded event occupies one frame. A complete execution cycle can record multiple events. A short encoder is appropriate for this definition; size is not evidence of missing behavior.

The **record** is the persisted Bus history: event segment files plus payload blobs, with an advisory manifest. It is the Bus's saved history, not a second executable model or a peer of Topology. Readers, writers, locking, recovery and replay are storage operations with distinct responsibilities under that ownership. Off-bus diagnostic sidecars are ancillary files, not facts admitted into Bus history.

## What framing.py actually does

Inspected current src/substrate/record/framing.py:45–65. frame(envelope) rejects an existing crc, converts values to canonical builtins, checks a key-order precondition, canonicalizes the dictionary, computes CRC32 of the bytes without crc, inserts crc into the encoded object, adds a newline and enforces the byte limit. The byte-splice is a serialization optimization which relies on crc sorting before every supplied field. CRC detects accidental damage; it is not authentication or semantic event validation.

verify_line parses JSON and checks its CRC. It returns a dictionary without crc. recover identifies the valid prefix and distinguishes an incomplete/damaged tail from interior damage followed by a valid line. These are useful storage responsibilities. They do not by themselves establish that a value is a valid Substrate Event.

Current writer append calls this encoder, writes the bytes, updates segment counters, applies fsync policy and rolls segments. The reader checks sequence continuity separately. Naming all of those operations 'frame' in prose obscures which guarantee comes from which operation.

## Concrete boundary defects

1. event.py build_envelope is a six-field dictionary constructor, with Any producer/payload values. Event and that dictionary repeat the same metadata. bus.py append_event constructs the dictionary, writes it, then constructs Event again from overlapping arguments. The memory/disk payload distinction is justified; independent metadata construction is not.
2. frame and verify_line accept/return dict[str, Any]. They validate physical integrity, not the required event field set or field types. Event.from_envelope additionally coerces and defaults metadata; it is not strict validation of a stored event.
3. A direct isolated source probe encoded {'seq': 0}, and verify_line returned it successfully despite its missing kind/schema/producer/t/payload. This demonstrates the boundary's actual guarantee, not proof that the ordinary Bus path emits malformed records.
4. The same probe encoded {} as b'{"crc":"a3a6bf43",}\n'. verify_line rejected the malformed JSON. The splice relies on a nonempty envelope but the function's accepted type does not enforce that precondition.
5. Reviewed target API r2 still says BusHistory.append(envelope: Mapping[str, CanonicalValue]) and Event.from_envelope(envelope: Mapping[str, CanonicalValue]). CanonicalValue improves value typing but does not specify the event's required fields or relationships. The file/symbol map moves framing and writer/reader routines without supplying a complete exact storage-boundary API. This is a real planning omission.

Probe command used source from this checkout: PYTHONPATH=substrate/src substrate/.venv/bin/python with frame/verify_line on the two dictionaries above. No files were written by the probe. Inspected source: event.py, bus.py, record/framing.py, record/record_writer.py, record/record_reader.py and tests/record/test_framing.py. These are current code observations, not assumptions drawn only from old specifications.

## Direction for the integrated next edition

The visible conceptual relationship should be: Topology contains Bus; Bus owns its history; an admitted Event is encoded into a stored frame; decoding validates storage and restores event data. Serialization is a representation boundary with a reason, unlike a second executable topology registration.

Prefer Event as the semantic append input. Build its metadata once. The history codec converts its payload/schema to the exact durable form, including blob references, and emits bytes. If a separate stored-event type is needed inside the codec, give it the exact six fields and precise payload/blob variants; keep it internal and explicitly derived from Event. Do not add a Frame object merely to make a twenty-line function look substantial.

Use names that state the operation, such as encode_event_frame and decode_event_frame, with checksum verification and event-schema validation distinguished. A decoded raw payload is not magically a typed live application payload: schema identity and the explicit restoration/decoding boundary must justify that conversion. Historical schema versions remain readable under their own contracts.

Retain canonical encoding, checksums, newline boundaries, size limits, blob storage, fsync, sequence checks and crash recovery where their contracts are supported. Remove ambiguous generic-dictionary entry points and duplicate metadata construction. Audit the writer's complete-write behavior, reader validation, history read types, manifests, replay and blob restoration as one storage path before declaring the exact target complete. This is a focused inspection obligation, not a claim those additional mechanisms are already broken.

The next integrated specification must settle exact signatures, ownership, target files, symbol dispositions and cards for this path and then receive correctness review. Updating only explanatory prose or renaming record to history would leave the problem intact. r2 remains the preserved reviewed baseline; implementation dispatch is reopened pending this correction.

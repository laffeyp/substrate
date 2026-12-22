---
id: 134
status: pending
phase: 6
pass_kind: docs
---

# Sprint 134 — draft6 §3.4 on-disk form is Event

## scope

`docs/specs/technical_spec/draft6.md` §3.4 states that the persisted bus record is the `Event` fields (plus `crc` on disk), not a separate envelope type in the public API.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/event/event.py`
- `docs/specs/technical_spec/draft6.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/technical_spec/draft6.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/technical_spec/draft6.md`

### Edits

1. **§3.3 step 1** (line 256). Old:

```markdown
1. Build the envelope (§3.4) without the `crc` field.
```

New:

```markdown
1. Build the event (§3.4) without the `crc` field.
```

2. **§3.3 step 4** (lines 260–261). Old:

```markdown
4. The frame on disk is the canonical serialization of the envelope
   *with* `crc: c` added (= `B_disk`), followed by `\n` (0x0A). Under
```

New:

```markdown
4. The frame on disk is the canonical serialization of the event
   *with* `crc: c` added (= `B_disk`), followed by `\n` (0x0A). Under
```

3. **§3.3 two canonical forms** (lines 267–272). Replace each word `envelope` with `event` in the `B_hash` and `B_disk` bullets (two occurrences in the opening clause of each bullet).

4. **§3.4 heading and opening** (lines 305–308). Old:

```markdown
### 3.4 The envelope

Every bus event is persisted as this envelope; field order on disk
```

New:

```markdown
### 3.4 The event on disk

Every bus event is persisted as these fields — the same shape as the
public `Event` Struct (§16); field order on disk
```

5. **§3.4 closing** (lines 320–323). Old:

```markdown
Application events are envelopes with a non-null `producer` field
and a user-declared `kind`. The v14 `ProducerEvent` wrapper is gone
(v15 change); the envelope itself carries everything the wrapper used
to.
```

New:

```markdown
Application events are `Event` values with a non-null `producer` field
and a user-declared `kind`. The v14 `ProducerEvent` wrapper is gone
(v15 change); the `Event` itself carries everything the wrapper used
to. There is no separate envelope type in the library API.
```

### Content assertions

- `git grep -n 'no separate envelope type' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n '### 3.4 The event on disk' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'Build the envelope' docs/specs/technical_spec/draft6.md` exits 1

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

§3.4 aligns wire layout with `substrate.event.Event` and removes a phantom envelope class from the contract.

## notes

Table columns and field semantics are unchanged; only naming and the explicit API tie.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes `event.py`.
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.
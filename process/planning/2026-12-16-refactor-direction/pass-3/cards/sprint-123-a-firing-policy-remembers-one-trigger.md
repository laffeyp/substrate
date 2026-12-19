---
id: 123
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 123 — a firing policy is given the memory of one Trigger

## scope

`admit` of the four firing policies takes the event and `seen`, the set of keys one Trigger has fired on, in place of five parameters over the state of every Trigger. `Trigger` gains `firing_policy` and `effective_cooldown`, which give the policy and the cooldown a run uses when the author left them out. The old `Firing` passes each Trigger its own set.

## prerequisites

- 073 (creates `trigger/trigger.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/trigger/trigger.py`
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/topology/definition.py`, `_firing_policy` and `_trigger_reg`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Once` fires once in a run, `PerKey` once for each key, `PerEvent` and `WhileTrue` each time.
- The recorded `firing_key` does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/trigger.py`
- `src/substrate/runtime/trigger_firing.py`

### Edits

Every old block of `trigger/trigger.py` is the text card 073 writes.

**`src/substrate/trigger/trigger.py`**, the classes `Once`, `PerEvent`, `PerKey` and `WhileTrue`. Old:

```python
class Once(Struct, frozen=True):
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        if idx in fired:
            return False, None
        fired.add(idx)
        return True, None


class PerEvent:
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


class PerKey(Struct, frozen=True):
    fn: Callable[[Event], Any]

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        key = self.fn(event)
        canonical = canonical_bytes(key)
        seen_keys = seen.get(idx)
        if seen_keys is None:
            seen_keys = set()
            seen[idx] = seen_keys
        if canonical in seen_keys:
            return False, None
        seen_keys.add(canonical)
        return True, key


class WhileTrue:
    def __init__(self, cooldown: Cooldown | None = None) -> None:
        self.cooldown = cooldown or Logical(0)

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None
```

New:

```python
class Once(Struct, frozen=True):
    def admit(self, event: Event, seen: set[bytes]) -> tuple[bool, Any]:
        if seen:
            return False, None
        seen.add(canonical_bytes(None))
        return True, None


class PerEvent:
    def admit(self, event: Event, seen: set[bytes]) -> tuple[bool, Any]:
        return True, None


class PerKey(Struct, frozen=True):
    fn: Callable[[Event], Any]

    def admit(self, event: Event, seen: set[bytes]) -> tuple[bool, Any]:
        key = self.fn(event)
        canonical = canonical_bytes(key)
        if canonical in seen:
            return False, None
        seen.add(canonical)
        return True, key


class WhileTrue:
    def __init__(self, cooldown: Cooldown | None = None) -> None:
        self.cooldown = cooldown or Logical(0)

    def admit(self, event: Event, seen: set[bytes]) -> tuple[bool, Any]:
        return True, None
```

**`src/substrate/trigger/trigger.py`**, in `Trigger`. Old:

```python
    @property
    def kinds(self) -> frozenset[str]:
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)
```

New:

```python
    @property
    def kinds(self) -> frozenset[str]:
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def firing_policy(self) -> FiringPolicy:
        return self.policy or PerEvent()

    @property
    def effective_cooldown(self) -> Cooldown:
        if self.cooldown is not None:
            return self.cooldown
        return self.policy.cooldown if isinstance(self.policy, WhileTrue) else Logical()
```

**`src/substrate/runtime/trigger_firing.py`**, lines 67–68. Old:

```python
        self._fired: set[int] = set()
        self._seen: dict[int, set[bytes]] = {}
```

New:

```python
        self._seen: dict[int, set[bytes]] = {}
```

**`src/substrate/runtime/trigger_firing.py`**, lines 125–127. Old:

```python
                do_fire, firing_key = trigger.policy.admit(
                    event, event.seq, self._fired, self._seen, index
                )
```

New:

```python
                do_fire, firing_key = trigger.policy.admit(
                    event, self._seen.setdefault(index, set())
                )
```

### Content assertions

- `sh -c '! git grep -n "append_index" -- src tests research'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.trigger import Once, PerKey; seen = set(); once = [Once().admit(None, seen)[0] for _ in range(2)]; keys = set(); per = [PerKey(lambda event: event).admit(k, keys) for k in (1, 1, 2)]; raise SystemExit(once != [True, False] or per != [(True, 1), (False, None), (True, 2)])"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/trigger.py src/substrate/runtime/trigger_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/trigger.py src/substrate/runtime/trigger_firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/topology tests/runtime tests/record tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `tests/runtime/test_robustness_storage_and_cooldown.py` runs `PerKey` with a cooldown.

## rules

- 14: `admit` takes the two things it reads.
- 15: the memory of one Trigger is one set, held by the one that fires it.
- 16: which policy and cooldown a Trigger has when none is given is the Trigger's fact.

## done criteria

No firing policy is given another Trigger's state.

## notes

`append_index` was read by no policy. `Once` marks its set with the canonical form of `None`, the key it records. No test or caller outside `trigger_firing.py` calls `admit` (`git grep -n '\.admit('`).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

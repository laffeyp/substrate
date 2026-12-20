---
id: 1017
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1017 — the session tests use the shared stand-ins

*Committed in substrate-ui.*

## scope

`tests/support/` has a driver that answers from a list and a topology held by a gate, since card 989. Four tests of the session still hold a copy. Each uses the shared one.

## prerequisites

- 989 (writes `scripted_replies.py` and `held_topology.py`)
- 941–957 (the places of the files)
- 961, 962, 965, 971 (change the files)
- 1012, 1014

## context_files

- `../standards/python-form.md`, rule 12
- `../sdd-kit-3/AGENTS.md`
- `tests/support/scripted_replies.py`, `tests/support/held_topology.py`
- `tests/topologies/session/language_analysis/test_language_lines.py`, `test_language_producer.py`, `test_language_view.py`
- `tests/topologies/session/session_tools/test_run_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each driver gives the replies it gave, in the same order.
- The pinned stream `language_producer.frames.json` does not change. Its two replies name the model `Scripted`, after the class that goes, and `ScriptedReplies` gives that name as its model.
- pytest collects the same tests, by name.

## artifact contract

### Files created

- none

### Files modified

- the four test files under `context_files`

### Edits

In the three tests of the language the class `Scripted` goes, whole. With the imports of each, new:

```python
from support.scripted_replies import ScriptedReplies
```

1. **`test_language_lines.py`**. In the head of `_turn`, `driver: Scripted` becomes `driver: ScriptedReplies`. In `_record`. Old:

```python
    root, driver = tmp_path / "record", Scripted()
```

New:

```python
    root, driver = tmp_path / "record", ScriptedReplies(REPLIES)
```

`ROOT`, which nothing reads, goes.

2. **`test_language_producer.py`**:

```
perl -pi -e 's/\bScripted\(lambda n: REPLIES\[n\]\)/ScriptedReplies(REPLIES)/g' tests/topologies/session/language_analysis/test_language_producer.py
```

In `test_a_jump_in_reply_length_is_a_drift`. Old:

```python
    driver = Scripted(lambda n: short[n % 3] if n < 22 else long_reply)
```

New:

```python
    driver = ScriptedReplies([*(short * 8)[:22], *[long_reply] * 4])
```

In `test_a_model_error_turn_is_not_measured`. Old:

```python
    _turn(root, Scripted(fail), "What port does it use?", 0)
```

New:

```python
    _turn(root, ScriptedReplies(map(fail, [0])), "What port does it use?", 0)
```

3. **`test_language_view.py`**, in `_record`. Old:

```python
    root, driver = tmp_path / "record", Scripted()
```

New:

```python
    root = tmp_path / "record"
    driver = ScriptedReplies([*(SHORT * 8)[:22], *[LONG] * 4])
```

4. **`test_run_topology.py`**. `HeldFirst`, `HeldSecond`, `HeldVocabulary` and `_held_topology` go, whole. With its imports, new:

```python
from support.held_topology import held_topology
```

In `_held_runs`. Old:

```python
        APP_BUILDERS, "best_of_n_verified", lambda responders, inputs, folder: _held_topology(gate)
```

New:

```python
        APP_BUILDERS, "best_of_n_verified", lambda responders, inputs, folder: held_topology(gate)
```

5. The imports nothing reads any more, and the format:

```
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

### Content assertions

- `sh -c '! git grep -nE "^class (Scripted|HeldFirst|HeldSecond|HeldVocabulary)[(:]|(^|[^A-Za-z_])Scripted\(" -- tests/topologies/session'`
- `uv run --project . ruff check --isolated --select F811,F821,F401 tests/topologies/session` returns 0
- The pinned stream does not change: `git diff --exit-code -- tests/fixtures/characterization`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/language_analysis/test_language_lines.py tests/topologies/session/language_analysis/test_language_producer.py tests/topologies/session/language_analysis/test_language_view.py tests/topologies/session/session_tools/test_run_topology.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_language_frame_stream_is_pinned` compares a whole record.

## rules

- 12: the shared stand-ins exist, and the copies would change for the same reason.

## done criteria

No test of the session holds a driver that answers from a list, or a topology held by a gate.

## notes

`plain_respond_to` writes the driver's `_model` into `usage.model` of each `ModelReply`, or the name of its class when it has none. The copies had none, so the pinned stream holds `Scripted`. Card 989 gives the shared driver that name as its `_model`. A probe ran `test_language_frame_stream_is_pinned` with such a driver, and it passed on the committed stream.

Both long sessions have 26 turns: 22 short replies, from a list of three in turn, and four long ones.

`map(fail, [0])` raises when the driver asks for its first reply, as `fail` was called before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies that go to their shared home: one concept.

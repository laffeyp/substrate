---
id: 343
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 343 — the public API drops `Subscription`

## scope

`src/substrate/__init__.py` and `docs/api.md` no longer name `Subscription`, and the page says what a projection of the old View form gives instead.

## prerequisites

- 340 (substrate-ui imports it no more)
- 342 (the View uses it no more)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`
- `docs/api.md`
- `tests/test_public_api.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every other public name stays, and the page has one heading for each.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

**`src/substrate/__init__.py`**, line 21. Old:

```python
from .event import BlobRef, Event, Subscription
```

New:

```python
from .event import BlobRef, Event
```

**`src/substrate/__init__.py`**, lines 226–228. Old:

```python
    "BlobStore",
    "Subscription",
    "ViewName",
```

New:

```python
    "BlobStore",
    "ViewName",
```

**`docs/api.md`**, line 78. Old:

```markdown
Deprecated: a View without `on` and `fold`, whose `make` returns a separate object with `subscription`, `update` and `value`, and `ViewShape` in `substrate.view`, the type of that object.
```

New:

```markdown
Deprecated: a View without `on` and `fold`, whose `make` returns a separate object, a projection, with `kinds`, `producers`, `update` and `value`. `kinds` holds the event kinds the projection listens to and `producers` the Producer kinds or instances.
```

**`docs/api.md`**, lines 729–739. Old:

````markdown
The size above which a payload's canonical encoding is written to the blob store and a stub is framed in its place.

### `Subscription`

```python
Subscription(kinds=frozenset(), producers=frozenset())
```

Deprecated: what a View, a Trigger or a Route listens to is its own `on`. The event kinds and the Producer kinds or instances a View or Route listens to. `matches(event)` is true when the event's kind is listed or its producer's kind or instance is listed; `is_empty()` is true when neither set holds a name. Defined in `substrate.event`.

### `ViewName`
````

New:

```markdown
The size above which a payload's canonical encoding is written to the blob store and a stub is framed in its place.

### `ViewName`
```

### Content assertions

- `sh -c '! grep -nwE "Subscription|subscription|ViewShape" src/substrate/__init__.py docs/api.md'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; assert 'Subscription' not in substrate.__all__ and not hasattr(substrate, 'Subscription')"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_guides_import.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states the public names it has.

## done criteria

`from substrate import Subscription` fails, and the page has no entry for it.

## notes

`tests/test_public_api.py` holds the page and `substrate.__all__` to the same names, so both change in one commit.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

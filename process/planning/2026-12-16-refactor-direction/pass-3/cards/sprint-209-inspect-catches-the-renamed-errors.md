---
id: 209
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 209 — `substrate inspect` catches the renamed errors

## scope

`cli/inspect.py` catches `ProducerNotFoundError` and `SequenceOutOfRangeError`, and names no old error name.

## prerequisites

- 001 (adds the two names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/exceptions.py`
- `src/substrate/cli/inspect.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An unknown Producer still gives one `[config]` line and exit 64.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/inspect.py`

### Edits

**`src/substrate/cli/inspect.py`**, line 11. Old:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

New:

```python
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
```

**`src/substrate/cli/inspect.py`**, lines 57–58. Old:

```python
            chain = list(trace_ancestry(root, producer))
        except (ProducerNotFound, SequenceOutOfRange) as exc:
```

New:

```python
            chain = list(trace_ancestry(root, producer))
        except (ProducerNotFoundError, SequenceOutOfRangeError) as exc:
```

**`src/substrate/cli/inspect.py`**, lines 69–70. Old:

```python
            exp = explain_producer(root, producer)
        except (ProducerNotFound, SequenceOutOfRange) as exc:
```

New:

```python
            exp = explain_producer(root, producer)
        except (ProducerNotFoundError, SequenceOutOfRangeError) as exc:
```

### Content assertions

- `sh -c '! grep -nwE "ProducerNotFound|SequenceOutOfRange" src/substrate/cli/inspect.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_command_line.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the command uses the names the library raises.

## done criteria

The command catches both errors under the names that end in `Error`.

## notes

The length of the function `inspect` and its flags are for pass 4, which rewrites the command line.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

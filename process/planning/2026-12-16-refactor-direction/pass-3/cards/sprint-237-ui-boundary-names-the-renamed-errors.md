---
id: 237
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 237 — substrate-ui's boundary gives the renamed record errors

## scope

In `../substrate-ui`, `substrate_boundary.py` gives `ProducerNotFoundError` and `SequenceOutOfRangeError`, and `daemon/runs/routes_records.py` catches them. Neither file names an old error name.

## prerequisites

- 015 (makes the two names public), and every substrate card of this pass that the deck orders before this one

## where this card runs

This card changes two files in `../substrate-ui` and is built and committed in that worktree, on its branch `pass3-run2`. It is the first card built there. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
test -d node_modules || npm ci
bash scripts/install-local-substrate.sh
```

The second command prints `pass3-run2` and the third prints nothing; otherwise stop. The last one installs the substrate of `../substrate` as it stands: substrate-ui runs on an installed copy, not on the source. The commit hook needs `node_modules`. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `substrate_boundary.py`
- `daemon/runs/routes_records.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A producer that is not in the record still gives 404 with the same text.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/substrate_boundary.py`
- `../substrate-ui/daemon/runs/routes_records.py`

### Edits

**`../substrate-ui/substrate_boundary.py`**, lines 110–112. Old:

```python
    ProducerNotFound as _ProducerNotFound,
    RecordNotAtRestError as _RecordNotAtRestError,
    SequenceOutOfRange as _SequenceOutOfRange,
```

New:

```python
    ProducerNotFoundError as _ProducerNotFoundError,
    RecordNotAtRestError as _RecordNotAtRestError,
    SequenceOutOfRangeError as _SequenceOutOfRangeError,
```

**`../substrate-ui/substrate_boundary.py`**, lines 148–150. Old:

```python
    ProducerNotFound=_ProducerNotFound,
    RecordGapError=RecordGapError,
    SequenceOutOfRange=_SequenceOutOfRange,
```

New:

```python
    ProducerNotFoundError=_ProducerNotFoundError,
    RecordGapError=RecordGapError,
    SequenceOutOfRangeError=_SequenceOutOfRangeError,
```

**`../substrate-ui/daemon/runs/routes_records.py`**, line 160. Old:

```python
    except (api.ProducerNotFound, api.SequenceOutOfRange) as exc:
```

New:

```python
    except (api.ProducerNotFoundError, api.SequenceOutOfRangeError) as exc:
```

### Content assertions

- `sh -c '! git grep -nwE "_?ProducerNotFound|_?SequenceOutOfRange" -- substrate_boundary.py daemon topologies launch command_line scripts tests'`

### Command exit codes

- `uv run --project . ruff check substrate_boundary.py daemon/runs/routes_records.py` returns 0
- `uv run --project . ruff format --check substrate_boundary.py daemon/runs/routes_records.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add substrate_boundary.py daemon/runs/routes_records.py
git commit -m "pass 3, card 237: the boundary gives the renamed record errors"
```

## observation contract

None; the card changes no behavior.

## rules

- 17: substrate-ui uses the names the library raises.

## done criteria

No file of substrate-ui names the two old names.

## notes

The boundary's other names do not change. `Subscription`, which it still gives, is deprecated and stays until pass 6; `topologies/session/views/projections.py`, `gen_demo_records.py` and one test use it, and pass 5 moves them with the session's Views.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

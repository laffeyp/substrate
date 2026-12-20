---
id: 174
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 174 — the fan-out review takes its flags and stand-ins from the code review

## scope

`example_topologies/fanout_review/` configures `code_review/`, and takes from it the four flags of a review and the stand-ins for its models, which both folders wrote.

## prerequisites

- 173 (writes `review_flags`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/fanout_review/`, its modules, as card 172 leaves them
- `example_topologies/code_review/command_line.py` and `ci_configuration.py`
- `tests/example_topologies/fanout_review/test_fanout_review.py`
- `pyproject.toml`, the last contract, as card 171 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The command keeps its eight flags, with their defaults and help: `--root`, `--model`, `--repository`, `--ref`, `--roles`, `--slow-roles`, `--linger` and `--quorum`.
- `FanoutReview` keeps `subject`, `reviewers`, `judge`, `roles`, `quorum`, `slow_roles`, `linger_seconds` and `deterministic`, and `ReviewSubject` keeps `ref`, `chars` and `content`.
- The committed record does not change.

## artifact contract

### Files created

- none

### Files modified

- `example_topologies/fanout_review/command_line.py`
- `example_topologies/fanout_review/ci_configuration.py`
- `tests/example_topologies/fanout_review/test_fanout_review.py`, its imports
- `pyproject.toml`, one line of a contract

### Edits

**`command_line.py`**. Old:

```python
from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder

from example_topologies.code_review import DEFAULT_ROLES

from .ci_configuration import stand_in_judge, stand_in_reviewers
from .topology import FanoutReview, ReviewSubject
```

New:

```python
from example_topologies.code_review.ci_configuration import stand_in_judge, stand_in_reviewers
from example_topologies.code_review.command_line import review_flags
from example_topologies.command_line import run_example
from example_topologies.responders import model_responder

from .topology import FanoutReview, ReviewSubject
```

In `_parser`. Old:

```python
        parents=[model_flags()],
```

New:

```python
        parents=[review_flags()],
```

Old:

```python
        help="the commit the working tree is compared with; %(default)s",
    )
    parser.add_argument(
        "--roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=DEFAULT_ROLES,
        help="who reviews; all five if left out",
    )
    parser.add_argument(
        "--slow-roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=(),
        help="the reviewers that wait before they read",
    )
    parser.add_argument(
        "--linger",
        type=float,
        default=0.0,
        help="seconds the slow reviewers wait; %(default)s",
    )
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many critiques start the judge, at most one for each role; %(default)s",
    )
    return parser
```

New:

```python
        help="the commit the working tree is compared with; %(default)s",
    )
    return parser
```

**`ci_configuration.py`**. Old:

```python
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from example_topologies.code_review import DEFAULT_ROLES
from substrate.topology.runtime import RunOptions
```

New:

```python
from example_topologies.code_review.ci_configuration import stand_in_judge, stand_in_reviewers
from substrate import RunResult
from substrate.topology.runtime import RunOptions
```

The two functions go:

```python
def stand_in_reviewers() -> dict[str, Responder]:
    return {role: DeterministicResponder(seed=seed) for seed, role in enumerate(DEFAULT_ROLES)}


def stand_in_judge() -> Responder:
    return DeterministicResponder(seed=99)


```

**`test_fanout_review.py`**, its imports, as cards 112, 161 and 171 leave them. The one line that imports `SUBJECT`, `stand_in_judge` and `stand_in_reviewers` from `example_topologies.fanout_review.ci_configuration`, which `ruff format` has broken into several, becomes:

```python
from example_topologies.code_review.ci_configuration import stand_in_judge, stand_in_reviewers
from example_topologies.fanout_review.ci_configuration import SUBJECT
```

**`pyproject.toml`**. Old:

```toml
  "example_topologies.fanout_review.** -> example_topologies.code_review",
]
```

New:

```toml
  "example_topologies.fanout_review.** -> example_topologies.code_review",
  "example_topologies.fanout_review.** -> example_topologies.code_review.**",
]
```

### Content assertions

- `sh -c '! grep -nE "DeterministicResponder|--quorum|--linger" example_topologies/fanout_review/*.py'`
- The command takes the flags it took:

```
sh -c 'uv run --locked --extra dev --python 3.12 python -m example_topologies.fanout_review --help > /tmp/fanout-help.txt; for flag in root model repository ref roles slow-roles linger quorum; do grep -q -- "--$flag" /tmp/fanout-help.txt || exit 1; done'
```

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py example_topologies.fanout_review` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies/fanout_review tests/example_topologies/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/fanout_review tests/example_topologies/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/fanout_review tests/test_structure.py` returns 0

## observation contract

`tests/example_topologies/fanout_review/test_command_line.py` runs the command on a real repository, with `--quorum 5`.

## rules

- 12: the flags and the stand-ins change when the review changes, so they are written with it.

## done criteria

`fanout_review/` holds what is its own: the changes of a repository and the event that records them.

## notes

`example_topologies/fanout_review/topology.py`, `__init__.py` and `__main__.py` were read. The first names `CodeReview` since card 172; none needs another change.

The old path `examples.fanout_review.command_line` still gives `DEFAULT_COMMIT` and `changed_files`, which do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules of one folder, one concept.

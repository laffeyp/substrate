---
id: 017
status: pending
phase: 4
pass_kind: functional
---

# Sprint 017 — text that is not valid Unicode is refused, and the run goes on

## scope

`_check` in `src/substrate/encoding.py` refuses a string that holds a lone surrogate, as a value and as a dict key, and names its path. What `_stringify_non_canonical` gives has such a character written as its escape, `\ud800`, so it is canonical itself. A Producer that emits such text gets one `ProducerEmittedInvalidEvent`, and the run goes on; today the run ends as failed.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, direction 29
- `process/planning/2026-12-16-refactor-direction/pass-3/CLOSE.md`, the last line
- `src/substrate/encoding.py`
- `src/substrate/bus/resolution.py`, `_resolve_emission`
- `tests/runtime/test_robustness_ingestion.py`

## signal contract

### Emits

- `substrate.ProducerEmittedInvalidEvent` (`reason`, `raw_payload`, `producer`, `at_path`), in a case where the run failed without it

### Consumes

- the files under `context_files`

### Invariants

- Every value that is canonical today has the same bytes and the same hash.
- No test is removed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `tests/runtime/test_robustness_ingestion.py`

### Edits

Line numbers are those of the files at `27931d79`.

**`src/substrate/encoding.py`**, line 37. Old:

```python
def _check(node: object, path: str = "$") -> None:
```

New:

```python
def _check_text(text: str, path: str) -> None:
    try:
        text.encode()
    except UnicodeEncodeError as error:
        raise NonCanonicalValueError("text that is not valid Unicode", path) from error


def _check(node: object, path: str = "$") -> None:
```

**`src/substrate/encoding.py`**, lines 52–55. Old:

```python
    if isinstance(node, str):
        return
    if isinstance(node, (list, tuple)):
        for i, item in enumerate(node):
```

New:

```python
    if isinstance(node, str):
        _check_text(node, path)
        return
    if isinstance(node, (list, tuple)):
        for i, item in enumerate(node):
```

**`src/substrate/encoding.py`**, lines 61 and 62. Old:

```python
                raise NonCanonicalValueError(f"non-str dict key {key!r}", path)
            _check(value, f"{path}.{key}")
```

New:

```python
                raise NonCanonicalValueError(f"non-str dict key {key!r}", path)
            _check_text(key, path)
            _check(value, f"{path}.{key}")
```

**`src/substrate/encoding.py`**, lines 105–107. Old:

```python
def _stringify_non_canonical(node: object) -> CanonicalValue:
    if node is None or isinstance(node, bool) or isinstance(node, str):
        return node
```

New:

```python
def _escape_surrogates(text: str) -> str:
    return text.encode(errors="backslashreplace").decode()


def _stringify_non_canonical(node: object) -> CanonicalValue:
    if node is None or isinstance(node, bool):
        return node
    if isinstance(node, str):
        return _escape_surrogates(node)
```

**`src/substrate/encoding.py`**, lines 120 and 121. Old:

```python
            (key if isinstance(key, str) else repr(key)): _stringify_non_canonical(value)
            for key, value in node.items()
```

New:

```python
            _escape_surrogates(key if isinstance(key, str) else repr(key)): (
                _stringify_non_canonical(value)
            )
            for key, value in node.items()
```

**`tests/runtime/test_robustness_ingestion.py`**, lines 5–11, the imports. Old:

```python
import math

from substrate.encoding import EncodingFailure, safe_raw, try_canonical
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
from substrate.runtime.execution import Runtime
from substrate.testing_support.assertions import assert_event, assert_no_event
```

New:

```python
import math

import pytest
from msgspec import Struct

from substrate.encoding import EncodingFailure, safe_raw, try_canonical
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
from substrate.runtime.execution import Runtime
from substrate.testing_support.assertions import assert_event, assert_no_event
from substrate.topology.topology import Initial, Topology
```

**`tests/runtime/test_robustness_ingestion.py`**, line 72. Old:

```python
async def test_non_canonical_resolved_input_becomes_input_build_failed(tmp_path):
```

New:

```python
class Answer(Struct, frozen=True):
    content: str | dict[str, int]


@pytest.mark.parametrize(
    ("content", "recorded"),
    [({"a\ud800": 1}, {"a\\ud800": 1}), ("a\ud800", "a\\ud800")],
    ids=["key", "value"],
)
async def test_a_lone_surrogate_is_refused_and_the_run_goes_on(tmp_path, content, recorded):
    async def answer(_):
        yield Answer(content=content)
        yield Answer(content="whole")

    producer = Producer(answer, (Answer,))
    topology = Topology(producers=(producer,), initial=(Initial(producer, None),))

    result = await topology.run(tmp_path)

    refused = assert_event(
        tmp_path, "substrate.ProducerEmittedInvalidEvent", reason="non_canonical_value"
    )
    assert refused["payload"]["at_path"] == "$.content"
    assert refused["payload"]["raw_payload"] == {"content": recorded}
    assert_event(tmp_path, "Answer", content="whole")
    assert result.status == "finalised"


async def test_non_canonical_resolved_input_becomes_input_build_failed(tmp_path):
```

### Content assertions

- `sh -c 'test "$(grep -c "_check_text(" src/substrate/encoding.py)" -eq 3'`
- `sh -c 'test "$(grep -c "_escape_surrogates(" src/substrate/encoding.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py tests/runtime/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py tests/runtime/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_encoding.py tests/runtime tests/record tests/bus tests/producer tests/termination tests/topology` returns 0

## observation contract

### Input fixtures

- A Producer that emits `Answer(content={"a\ud800": 1})`, or `Answer(content="a\ud800")`, and then `Answer(content="whole")`.

### Expected runtime signals

- One `substrate.ProducerEmittedInvalidEvent` with `reason` `non_canonical_value`, `at_path` `$.content` and the text with the escape written out.
- Then `Answer` with `content` "whole", and `substrate.RunFinalised` with no error.

## rules

- 12: Python's own `backslashreplace` writes the escape; `NonCanonicalValueError` and the path are those `_check` already uses.
- 16: what may be encoded is decided once, in `_check`, before the encoder sees it.
- 19: the failure is raised where the value enters, with its cause, and is recorded where something can be done about it.
- 21: the test reads the record of a run.

## done criteria

A model's reply that holds broken Unicode costs the run one event and not the run.

## notes

RFC 8785 takes only valid Unicode. What a run does at `27931d79`, by a probe:

| Emitted | Today |
| --- | --- |
| the key | `try_canonical` raises `UnicodeEncodeError` from `rfc8785`, which sorts keys as UTF-16; the run ends `failed`, `kernel_error` |
| the value | `try_canonical` refuses it, but its `raw` still holds the surrogate, so the refusal cannot be written; the run ends `failed`, `kernel_error` |

In neither is there a `ProducerEmittedInvalidEvent`. `pass-3/CLOSE.md` names the first; the second is the same fault one step later. Direction 29 has it mended in the pass that finds it.

A key is refused at the path of the dict that holds it, as a key that is no string is, so the path itself never holds the bad character.

The text of this card's two files was run in the scratchpad, with an import hook in the place of `substrate.encoding`. The two new cases fail on today's module and pass on the new one, and with the folders of the last command 540 tests passed. `try_canonical` took 2.99 and then 3.14 microseconds on a small event, 238 and then 261 on a dict of 400 short fields, and no longer on a text of 60 KB.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

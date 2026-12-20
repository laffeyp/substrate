---
id: 025
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 025 — the usage of an Ollama reply is read from the reply

## scope

The three tests of `tests/substrate_language_models/test_metering.py` that called `OllamaResponder._usage` and `_content` read the usage and the text from a `ModelResponse`.

## prerequisites

- 014 (moves the test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/test_metering.py`
- `src/substrate_language_models/ollama/responder.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The figures asserted do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/test_metering.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 014 changes only its imports.

Lines 76–104, from `def test_ollama_usage_parse_reads_the_discarded_fields` to the end of the file. New:

```python
def test_the_usage_of_an_ollama_reply_counts_its_tokens_and_the_time_of_its_two_phases():
    reply = OllamaResponder("llama3.2:1b").streamed_reply(
        "20",
        {
            "prompt_eval_count": 137,
            "eval_count": 12,
            "prompt_eval_duration": 400_000_000,
            "eval_duration": 2_000_000_000,
            "load_duration": 5_000_000_000,
            "total_duration": 7_400_000_000,
            "done": True,
        },
    )

    assert reply.text == "20"
    assert reply.usage == ModelUsage(
        model="llama3.2:1b", prompt_tokens=137, completion_tokens=12, wall_ms=2400
    )


@pytest.mark.parametrize(
    ("reported", "usage"),
    [
        (
            {"total_duration": 1_500_000_000, "eval_count": 3},
            ModelUsage(model="m", prompt_tokens=0, completion_tokens=3, wall_ms=1500),
        ),
        ({}, ModelUsage(model="m", prompt_tokens=0, completion_tokens=0, wall_ms=0)),
    ],
    ids=["no-phases", "nothing"],
)
def test_the_usage_of_a_reply_that_reports_less(reported, usage):
    assert OllamaResponder("m").streamed_reply("x", reported).usage == usage
```

Line 5. Old:

```python
from msgspec import Struct
```

New:

```python
import pytest
from msgspec import Struct
```

### Content assertions

- `sh -c '! grep -nE "\._(usage|content)\(" tests/substrate_language_models/test_metering.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/test_metering.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/test_metering.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_metering.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 16: the usage is compared as the one value it is.
- 21: it is read through `streamed_reply`, which a caller uses.

## done criteria

`SLF001` finds nothing in the file.

## notes

`ModelUsage.estimated` is `False` by default, so each comparison also checks it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

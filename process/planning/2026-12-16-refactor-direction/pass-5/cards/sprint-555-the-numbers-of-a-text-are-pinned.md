---
id: 555
status: pending
phase: 5
pass_kind: functional
---

# Sprint 555 — the numbers of a text are pinned

*Committed in substrate-ui.*

## scope

`tests/language/test_numbers_are_pinned.py` holds three digests taken from `c8944615`: of the tokens, sentences and units of 1,262 committed texts, of every measure and partial of their profiles, and of the language lines of one list of events. The cards that rewrite the measures run it.

## prerequisites

- 554 (the path of `profile`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/lines.py`
- `topologies/session/language_analysis/text_measurement/profile.py`, `text.py`
- `tests/language/test_language_measures_304.py`, where the texts are read

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- No module of the app changes.

## artifact contract

### Files created

- `tests/language/test_numbers_are_pinned.py`

### Files modified

- none

### Edits

**`tests/language/test_numbers_are_pinned.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a text gives the numbers it gave: its tokens, its profile and its language lines.

A digest covers every value but those a zlib build may change."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from topologies.session.language_analysis.lines import language_lines
from topologies.session.language_analysis.text_measurement import parse
from topologies.session.language_analysis.text_measurement.profile import profile

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "language"
FROM_THE_COMPRESSOR = {"compression_ratio", "ncd", "compressor", "instrument_sha256"}


def _committed_texts() -> list[str]:
    cases = json.loads((FIXTURES / "substrate-text-1.json").read_text(encoding="utf-8"))["cases"]
    replies = [
        json.loads(line)["text"]
        for path in sorted((FIXTURES / "replies").rglob("*.jsonl"))
        for line in path.read_text(encoding="utf-8").split("\n")
        if line
    ]
    return [case["text"] for case in cases] + replies


def _settled(value: object) -> object:
    if isinstance(value, float):
        return format(value, ".9g")
    if isinstance(value, dict):
        return {
            key: _settled(held) for key, held in value.items() if key not in FROM_THE_COMPRESSOR
        }
    if isinstance(value, (list, tuple)):
        return [_settled(held) for held in value]
    return value


def _digest(values: Iterable[object]) -> str:
    digest = hashlib.sha256()
    for value in values:
        digest.update(json.dumps(_settled(value), ensure_ascii=False).encode() + b"\n")
    return digest.hexdigest()


def _split(text: str) -> list[object]:
    parsed = parse(text)
    units = [[(token.text, token.kind) for token in unit] for unit in parsed.units]
    return [units, [[token.text for token in sentence] for sentence in parsed.sentences]]


def _measured(text: str) -> list[object]:
    measured = profile(text)
    return [measured.measures, measured.partials]


def _message(text: str, turn: int, source: str) -> tuple[str, dict[str, Any]]:
    return "UserMessage", {"text": text, "turn_index": turn, "slash_source": source}


def _reply(
    text: str, stop_reason: str, turn: int, step: int, **more: object
) -> tuple[str, dict[str, Any]]:
    written = {"text": text, "stop_reason": stop_reason, "turn_index": turn, "step": step}
    return "ModelReply", {**written, **more}


RECORDED: list[tuple[str, dict[str, Any]]] = [
    ("substrate.RunStarted", {"name": "session"}),
    _reply("A reply before any message.", "end_turn", 0, 0),
    (
        "SessionStarted",
        {
            "session_id": "s_lines",
            "driver_model": "first",
            "workspace_shape": "flat",
            "length": "terse",
            "tone": "dry",
        },
    ),
    _message("What port does the service use?", 0, "chat"),
    ("PromptComposed", {"text": "What port does the service use?", "system": "Be brief."}),
    _reply("I will look.", "tool_use", 0, 0, usage={"model": "first-1"}),
    ("ToolResult", {"tool": "read_file", "output": "port: 8080"}),
    _reply("The service uses port 8080.", "end_turn", 0, 1, model_usage={"model": "first-2"}),
    ("SessionChanged", {"field": "driver", "old": "first", "new": "second"}),
    ("SessionChanged", {"field": "no_setting", "old": "", "new": "x"}),
    _message("Summarise the config for the parent.", 1, "delegate"),
    ("PromptComposed", {"text": "Summarise the config for the parent."}),
    _reply("It sets one port.", "wrap_up", 1, 0, usage={}),
    _message("Nobody answers this.", 2, "chat"),
]


def test_each_committed_text_splits_into_the_tokens_it_did() -> None:
    texts = _committed_texts()

    assert len(texts) == 1262
    assert (
        _digest(_split(text) for text in texts)
        == "092608c601f1886868d739882d96a20dc25ad9b4c804f0078497efcbb4790c7c"
    )


def test_each_committed_text_has_the_profile_it_had() -> None:
    assert (
        _digest(_measured(text) for text in _committed_texts())
        == "8f2383f4c648dd1bc47eb4dce3fad7c07861294f65961cf16d1800c11496b61d"
    )


def test_a_record_gives_the_lines_it_gave() -> None:
    events = [
        {"seq": seq, "t": float(seq), "kind": kind, "payload": payload}
        for seq, (kind, payload) in enumerate(RECORDED)
    ]

    lines = list(language_lines(events))

    assert len(lines) == 15
    assert _digest(lines) == "f7e0b16cc7c93e140588e88939b48394ca3117886941d2375b36aab321e686e0"
```

### Content assertions

- `git diff --exit-code HEAD -- topologies`

### Command exit codes

- `uv run --project . ruff check tests/language/test_numbers_are_pinned.py` returns 0
- `uv run --project . ruff format --check tests/language/test_numbers_are_pinned.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/language/test_numbers_are_pinned.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/language/test_numbers_are_pinned.py -q -p no:cacheprovider` returns 0

## observation contract

The test passes on the code as it stands before any measure is rewritten. A digest that does not match is a changed number, and the builder stops.

## rules

- 21: each test asks one thing, through the names a caller uses.

## done criteria

A change of one count in one text fails a test.

## notes

The writer computed the first two digests twice on the untouched tree, and they agreed. The numbers are written to nine digits, so the last bit of a logarithm may differ between two machines. `compression_ratio` and `ncd` depend on the build of zlib, whose version each profile names; their tests compare them with zlib itself.

The order of the keys is in the digest, because a profile is written to the record in that order.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One new test, one concept.

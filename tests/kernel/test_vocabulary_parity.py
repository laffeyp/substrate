# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the lifecycle kinds in the signal vocabulary match the lifecycle event Structs."""

from __future__ import annotations

import json
from pathlib import Path

import msgspec

import substrate.runtime.lifecycle_events as lifecycle
from substrate.event.kinds import RESERVED_PREFIX

_CURRENT_VOCAB = Path(__file__).resolve().parents[2] / "process" / "signals" / "current.json"


def _code_lifecycle_kind_names() -> set[str]:
    names = set()
    for obj in vars(lifecycle).values():
        if (
            isinstance(obj, type)
            and issubclass(obj, msgspec.Struct)
            and obj is not msgspec.Struct
            and obj.__module__ == lifecycle.__name__
            and obj.__struct_config__.frozen
            and "wire_kind" in getattr(obj, "__annotations__", {})
        ):
            names.add(obj.__name__)
    return names


def _vocab_lifecycle_kind_names() -> set[str]:
    vocab = json.loads(_CURRENT_VOCAB.read_text())
    return {
        tag["name"].removeprefix(RESERVED_PREFIX)
        for tag in vocab["tags"]
        if tag["name"].startswith(RESERVED_PREFIX)
    }


def test_vocabulary_lifecycle_tags_match_code_structs() -> None:
    code = _code_lifecycle_kind_names()
    vocab = _vocab_lifecycle_kind_names()

    assert code == vocab, (
        f"lifecycle vocabulary parity broke.\n"
        f"  in code (lifecycle.py) but not in current.json: {sorted(code - vocab)}\n"
        f"  in current.json but not in code: {sorted(vocab - code)}"
    )


def test_both_sides_are_the_twelve_lifecycle_kinds() -> None:
    assert len(_code_lifecycle_kind_names()) == 12
    assert len(_vocab_lifecycle_kind_names()) == 12

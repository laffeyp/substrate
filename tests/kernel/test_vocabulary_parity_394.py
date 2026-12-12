# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 394 — gate the locked lifecycle vocabulary against the code.

`process/signals/current.json` (the locked vocabulary, symlinked to `0.5.json`) documents the
twelve reserved `substrate.*` lifecycle kinds. Nothing checked that document against the code, and
the version pointer had already drifted (`constants.VOCAB_VERSION` and its comments cited 0.3/0.4
while `current.json` points at 0.5). This test closes the loop for the TAG SET: the kinds the
vocabulary names and the kinds the kernel can actually emit must be the same twelve, or the build
fails.

The code's source of truth is the frozen msgspec Structs DEFINED in `src/substrate/lifecycle.py`
(one per lifecycle kind; `ProducerRef`, imported from `types.py`, is not one of them). The code set
is derived by importing the module and collecting those Structs programmatically — never a
hand-copied list, which would be a second place to drift. A wire kind is `substrate.` + the Struct's
class name (`constants.RUN_STARTED == "substrate.RunStarted"` beside `class RunStarted`), so the
vocabulary's tag names minus the `substrate.` prefix must equal the Struct class names.

What the gate catches: a new kernel lifecycle Struct added without a vocabulary bump (code set gains
a name the vocabulary lacks), and a vocabulary tag with no backing Struct (vocabulary names a kind
the code cannot emit). Both fail, named by which side carries the extra.
"""

from __future__ import annotations

import json
from pathlib import Path

import msgspec

import substrate.kernel.lifecycle as lifecycle
from substrate.kernel.constants import RESERVED_PREFIX

_CURRENT_VOCAB = Path(__file__).resolve().parents[2] / "process" / "signals" / "current.json"


def _code_lifecycle_kind_names() -> set[str]:
    """Class names of the frozen lifecycle Structs DEFINED in `lifecycle.py`.

    Collected by walking the module namespace, not read off any hand-maintained list: a frozen
    `msgspec.Struct` subclass whose `__module__` is this module. `ProducerRef` (`__module__`
    `substrate.types`) and the `Struct` base are excluded by that test.
    """
    names = set()
    for obj in vars(lifecycle).values():
        if (
            isinstance(obj, type)
            and issubclass(obj, msgspec.Struct)
            and obj is not msgspec.Struct
            and obj.__module__ == lifecycle.__name__
            and obj.__struct_config__.frozen
            # Lifecycle Structs carry `wire_kind: ClassVar[str]` (RUN_STARTED, TRIGGER_FIRED, ...).
            # The merged kernel/event.py also holds types.py's data carriers (Event, ProducerRef,
            # BlobRef, Subscription, ModelRequest, ModelResponse, ModelUsage) and the manifest
            # Structs (Fingerprint, ProducerKindManifest, TriggerManifest, RouteManifest,
            # TopologyManifest); none of those is a lifecycle event.
            and "wire_kind" in getattr(obj, "__annotations__", {})
        ):
            names.add(obj.__name__)
    return names


def _vocab_lifecycle_kind_names() -> set[str]:
    """Lifecycle tag names from `current.json`, minus the reserved `substrate.` prefix."""
    vocab = json.loads(_CURRENT_VOCAB.read_text())
    return {
        tag["name"].removeprefix(RESERVED_PREFIX)
        for tag in vocab["tags"]
        if tag["name"].startswith(RESERVED_PREFIX)
    }


def test_vocabulary_lifecycle_tags_match_code_structs() -> None:
    """The locked vocabulary's lifecycle tag set equals the code's frozen-Struct set, both ways."""
    code = _code_lifecycle_kind_names()
    vocab = _vocab_lifecycle_kind_names()

    # Both ways, with the asymmetric diffs named so a failure says which side drifted.
    assert code == vocab, (
        f"lifecycle vocabulary parity broke.\n"
        f"  in code (lifecycle.py) but not in current.json: {sorted(code - vocab)}\n"
        f"  in current.json but not in code: {sorted(vocab - code)}"
    )


def test_both_sides_are_the_twelve_lifecycle_kinds() -> None:
    """Guards the gate itself: each side is exactly the twelve kinds, so neither collapsed to empty
    (an empty set equals an empty set and would pass the parity test vacuously)."""
    assert len(_code_lifecycle_kind_names()) == 12
    assert len(_vocab_lifecycle_kind_names()) == 12

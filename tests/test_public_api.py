# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`docs/api.md` names the public API, and `substrate.__all__` is that list."""

from __future__ import annotations

import re
from pathlib import Path

import substrate

DOCUMENT = Path(__file__).parents[1] / "docs" / "api.md"


def _documented() -> list[str]:
    headings = re.findall(r"^### (.+)$", DOCUMENT.read_text(encoding="utf-8"), flags=re.M)
    return [name for heading in headings for name in re.findall(r"`(\w+)`", heading)]


def test_the_document_and_the_package_name_the_same_api() -> None:
    documented = _documented()
    assert len(documented) == len(set(documented))
    assert sorted(documented) == sorted(substrate.__all__)


def test_every_public_name_resolves() -> None:
    assert [name for name in substrate.__all__ if not hasattr(substrate, name)] == []

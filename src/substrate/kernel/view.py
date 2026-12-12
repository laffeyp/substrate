# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""View handle (r4:908). Split out of declaration.py."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from .names import ViewName


@dataclass(frozen=True)
class View[T]:
    """A declaration-side View handle: its derived name, a factory that mints the runtime View
    (a fresh projection per run), and a ``decode`` that types what ``value()`` returns."""

    name: ViewName
    make: Callable[[], Any]  # returns kernel's runtime View (kind_buffer resolves via api)
    decode: Callable[[Any], T]
    namespace: str | None = None

    @property
    def wire_name(self) -> ViewName:
        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")

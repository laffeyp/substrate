# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""View handle and the kind_buffer helper (r4:908). Split out of declaration.py."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import msgspec

from .constants import ViewName, _kebab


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


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    """A View over every event of one kind, decoded to a tuple of that Struct. The name derives
    from the kind (``kind-buffer-candidate``) unless pinned. The factory imports `api.KindBuffer`
    at call time so this module's module-load does not reach the api layer."""
    from substrate import api  # function-local to keep kernel at the bottom

    nm = ViewName(name.value if name is not None else f"kind-buffer-{_kebab(of.__name__)}")
    return View(
        nm,
        lambda: api.KindBuffer(of.__name__),
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )

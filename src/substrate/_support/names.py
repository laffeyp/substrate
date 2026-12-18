# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from typing import NewType as _NewType

from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..utils import kebab
from ..view.definition import ViewName

__all__ = [
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]

TriggerId = _NewType("TriggerId", str)


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def always(_c):  # type: ignore[no-untyped-def]
    return True

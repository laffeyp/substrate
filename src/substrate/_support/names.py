# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from typing import NewType as _NewType

from ..utils import kebab

__all__ = [
    "CanonicalValue",
    "ContentHash",
    "InstanceId",
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]

ProducerKind = _NewType("ProducerKind", str)
TriggerId = _NewType("TriggerId", str)
RouteId = _NewType("RouteId", str)
ViewName = _NewType("ViewName", str)
InstanceId = _NewType("InstanceId", str)
ContentHash = _NewType("ContentHash", str)
CanonicalValue = _NewType("CanonicalValue", str)


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def always(_c):  # type: ignore[no-untyped-def]
    return True

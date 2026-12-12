# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
import re as _re
from typing import NewType as _NewType

# Identifier types the runtime computes from the declaration (design review r3,
# "Names on the record"). They are `str` at run time and distinct to the type checker.
ProducerKind = _NewType("ProducerKind", str)
TriggerId = _NewType("TriggerId", str)
RouteId = _NewType("RouteId", str)
ViewName = _NewType("ViewName", str)
InstanceId = _NewType("InstanceId", str)
ContentHash = _NewType("ContentHash", str)
CanonicalValue = _NewType("CanonicalValue", str)


def _kebab(name: str) -> str:
    """Kebab-case a PascalCase / snake_case identifier."""
    return _re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def _wire_kind(t: type) -> str:
    """The event kind a Struct type names on the bus. A lifecycle Struct reserves a dotted
    kernel kind via a ``wire_kind`` ClassVar; an application Struct's kind is its class name."""
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _always(_c):  # type: ignore[no-untyped-def]
    return True

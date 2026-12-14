# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
import re as _re
from typing import NewType as _NewType

ProducerKind = _NewType("ProducerKind", str)
TriggerId = _NewType("TriggerId", str)
RouteId = _NewType("RouteId", str)
ViewName = _NewType("ViewName", str)
InstanceId = _NewType("InstanceId", str)
ContentHash = _NewType("ContentHash", str)
CanonicalValue = _NewType("CanonicalValue", str)


def kebab(name: str) -> str:
    return _re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def always(_c):  # type: ignore[no-untyped-def]
    return True

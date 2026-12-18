# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from ..producer.definition import ProducerKind
from ..route.route import RouteId
from ..trigger.definition import TriggerId, always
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


def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__

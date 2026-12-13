# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import pytest

from substrate.kernel.runtime import Runtime


def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    kinds: set[str] = set()
    flush = Runtime._flush_scheduled

    def flush_then_cancel(self: Runtime) -> None:
        before = set(self.live_instances())
        flush(self)
        for inst in set(self.live_instances()) - before:
            if self.live_instances().get(inst) in kinds:
                self.cancel_producer(inst, cause="external", caller="test:bootstrap-esc")

    monkeypatch.setattr(Runtime, "_flush_scheduled", flush_then_cancel)
    return kinds

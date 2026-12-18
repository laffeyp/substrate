# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists the source lines that write an exception's repr, for tests that forbid it."""

from collections.abc import Iterable
from pathlib import Path

import substrate


def sites_writing_a_repr(relative_paths: Iterable[str], root: Path | None = None) -> list[str]:
    root = root or Path(substrate.__file__).resolve().parent
    offenders = []
    for relative in relative_paths:
        for number, line in enumerate((root / relative).read_text().splitlines(), 1):
            if "repr(exc)" in line or "{exc!r}" in line:
                offenders.append(f"{relative}:{number}")
    return offenders

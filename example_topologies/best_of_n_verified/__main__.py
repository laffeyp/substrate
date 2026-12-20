# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs best-of-N verified as a command; its `--help` lists the flags."""

import sys

from .command_line import main

sys.exit(main())

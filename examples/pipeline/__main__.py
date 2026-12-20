# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the pipeline: `python -m examples.pipeline --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())

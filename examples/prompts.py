# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `example_topologies.prompts`, which also takes the old names of the packages."""

from __future__ import annotations

from jinja2 import Environment

from example_topologies import prompts


def prompt_environment(*packages: str) -> Environment:
    return prompts.prompt_environment(*(_new_name(package) for package in packages))


def _new_name(package: str) -> str:
    if not package.startswith("examples."):
        return package
    return f"example_topologies.{package.removeprefix('examples.')}"

#!/usr/bin/env bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# A walk through what Substrate does, over the committed records of three example topologies.
# It calls no model and needs no network, only the dev install:
#
#   uv run bash demo.sh        (or: source .venv/bin/activate && bash demo.sh)
#
# Each record is what one of their runs left. The Producers were deterministic stand-ins, so
# `python -m example_topologies.ensemble` writes the same events again. docs/demo.md says what to look for.

set -euo pipefail
ENSEMBLE=example_topologies/ensemble/records/ci_mode.record
PIPELINE=example_topologies/pipeline/records/ci_mode.record
WRITING=example_topologies/code_synthesis/records/ci_mode_inner.record
hr() { printf '\n\033[1m%s\033[0m\n' "$*"; }

hr "1. Ensemble and adjudicator: concurrent Producers, and a Producer started by a Predicate"
substrate tail "$ENSEMBLE"
hr "   replay it: the state and every decision, each input verified by hash"
substrate replay "$ENSEMBLE" --level 2

hr "2. Retry, escalate, pause for a person: a failure's reason carried by a Route"
substrate tail "$PIPELINE"
hr "   replay:"
substrate replay "$PIPELINE" --level 2

hr "3. Code checked while it is written: a Trigger for each declaration"
substrate tail "$WRITING"
hr "   replay:"
substrate replay "$WRITING" --level 2

hr "4. Provenance: how did the artifact come to exist? (the chain of causes to RunStarted)"
publisher="$(substrate tail "$WRITING" --kind ArtifactReady | grep -oE 'publish\[[0-9A-Z]+\]')"
substrate inspect "$WRITING" --producer "$publisher" --ancestry

hr "5. The release gate: the conformance suite, one topology for each property of the spec"
substrate conformance --no-perf

hr "Done. Every line above is a query over a committed record: read the log, never the runtime's mind."

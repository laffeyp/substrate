# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the pipeline, its run to the pause, and its resumption, from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from msgspec import convert

from example_topologies.command_line import model_flags, run_example
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate import TERMINATION_MATCHED, Decision, Initial, read_record
from substrate_language_models.model_call import Responder

from .ci_configuration import FAULTS, ROWS, stand_in_transformer
from .report import report
from .topology import OPERATOR, Pipeline, RetryExhausted, operator_override

MAX_TOKENS = 64


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.pipeline",
        description=(
            f"Transforms rows. Row {FAULTS.once} fails once, row {FAULTS.always} always, and row "
            f"{FAULTS.malformed} cannot be read. The run pauses until --override recovers a row."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--rows", nargs="+", default=ROWS, help="the text of each row")
    parser.add_argument(
        "--override",
        type=int,
        metavar="ROW",
        help="resume the paused run in --root and recover this row",
    )
    return parser


def _model_transformer(model: str) -> Responder:
    system = (
        prompt_environment("example_topologies.pipeline")
        .get_template("transform_system.j2")
        .render()
    )
    return model_responder(model, system=system, max_tokens=MAX_TOKENS)


def _is_paused(events: Sequence[dict[str, Any]]) -> bool:
    if not events or events[-1]["kind"] != TERMINATION_MATCHED:
        return False
    return bool(events[-1]["payload"]["decision"] == Decision.PAUSE_AWAIT_INPUT)


def _waits_for(record_root: Path, row: int) -> bool:
    events = list(read_record(record_root, resolve_blobs=True))
    escalated = (event["payload"] for event in events if event["kind"] == RetryExhausted.__name__)
    return _is_paused(events) and row in [convert(e, RetryExhausted).row for e in escalated]


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.override is not None and not _waits_for(arguments.root, arguments.override):
        parser.error(f"{arguments.root} holds no run that paused for row {arguments.override}")
    model = arguments.model
    pipeline = Pipeline(
        arguments.rows,
        transformer=stand_in_transformer() if model is None else _model_transformer(model),
        faults=FAULTS,
        deterministic=model is None,
    )
    if arguments.override is None:
        return run_example(pipeline.run(arguments.root, persistent=True), report)
    override = operator_override(arguments.override, note="approved on the command line")
    return run_example(pipeline.resume(arguments.root, Initial(OPERATOR, override)), report)

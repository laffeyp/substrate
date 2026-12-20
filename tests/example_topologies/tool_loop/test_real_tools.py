# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tool loop with the file and shell tools: their results, reports, caps and context."""

import struct
import zlib

import pytest

from example_topologies.tool_loop import ToolLoop, ToolProgress, ToolResult, listed, scripted_step
from substrate import BlobRef, RunStatus, read_record
from substrate.encoding import canonical_bytes
from substrate.event.lifecycle import PredicateQuarantined, ProducerFailed
from substrate.record.blobstore import BlobStore
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
from substrate_tools import Tool
from substrate_tools.tool import ToolContext
from tests.support.host_tools import requires_sips
from example_topologies.recorded_events import recorded
from tests.support.tool_argument_suite import file_and_shell_tools

CAP_BYTES = 48_000


def _loop(tools, *calls):
    return ToolLoop(
        model_step=scripted_step(listed(calls)), tools=tools, deterministic=False, max_steps=8
    )


async def _results(folder, *calls):
    run = await _loop(file_and_shell_tools(folder), *calls).run(folder / "run")
    assert run.status is RunStatus.FINALISED
    assert recorded(folder / "run", ProducerFailed) == []
    return recorded(folder / "run", ToolResult)


def _red_png(width, height):
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    rows = b"".join(b"\x00" + b"\xff\x00\x00" * width for _ in range(height))
    chunks = [(b"IHDR", header), (b"IDAT", zlib.compress(rows)), (b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
        for tag, data in chunks
    )


@pytest.mark.timeout(20)
async def test_a_file_is_written_read_and_edited(tmp_path):
    results = await _results(
        tmp_path,
        ("write_file", ["work.txt", "alpha\nbeta\n"]),
        ("read_file", ["work.txt"]),
        ("edit_file", ["work.txt", "beta", "BETA"]),
        ("read_file", ["work.txt"]),
        ("edit_file", ["work.txt", "nope", "x"]),
    )

    assert [result.ok for result in results] == [True, True, True, True, False]
    assert [results[1].output, results[3].output] == ["1\talpha\n2\tbeta", "1\talpha\n2\tBETA"]
    assert "search text not found" in results[4].error


@pytest.mark.timeout(20)
async def test_an_edit_that_fits_two_places_changes_nothing(tmp_path):
    code = tmp_path / "code.py"
    code.write_text("x = 1\ny = x = 12\n", encoding="utf-8")

    (result,) = await _results(tmp_path, ("edit_file", ["code.py", "x = 1", "x = 99"]))

    assert not result.ok
    assert "not unique" in result.error
    assert code.read_text(encoding="utf-8") == "x = 1\ny = x = 12\n"


@pytest.mark.timeout(20)
async def test_a_call_without_an_argument_names_it(tmp_path):
    (result,) = await _results(tmp_path, ("write_file", ["x.txt"]))

    assert not result.ok
    assert result.error == "write_file: missing required argument(s): text"


async def test_a_second_write_is_refused_in_one_run_and_not_in_the_next(tmp_path):
    loop = _loop(
        file_and_shell_tools(tmp_path),
        ("write_file", ["app.py", "v1"]),
        ("write_file", ["app.py", "v2"]),
    )

    for number in (1, 2):
        run = await loop.run(tmp_path / f"run-{number}")
        assert run.status is RunStatus.FINALISED

    for number in (1, 2):
        first, second = recorded(tmp_path / f"run-{number}", ToolResult)
        assert first.ok
        assert not second.ok
        assert second.error.startswith("you already wrote app.py and have not run or read it")
    assert (tmp_path / "app.py").read_text(encoding="utf-8") == "v1"


@pytest.mark.timeout(20)
async def test_an_answer_too_large_for_the_record_does_not_stop_the_loop(tmp_path):
    files = [f"{'long' * 50}_{number}.py" for number in range(250)]
    for name in files:
        (tmp_path / name).write_text("x = 1\n", encoding="utf-8")

    (result,) = await _results(tmp_path, ("glob", ["**/*.py", str(tmp_path)]))

    assert result.ok
    assert result.step == 0
    (payload,) = [
        frame["payload"] for frame in read_record(tmp_path / "run") if frame["kind"] == "ToolResult"
    ]
    assert "step" in payload and "$blob" not in payload
    assert recorded(tmp_path / "run", PredicateQuarantined) == []


@pytest.mark.timeout(20)
@pytest.mark.parametrize("line", ["the quick brown fox jumped", "\u6587" * 60, '"\\\t' * 30])
async def test_a_long_read_is_cut_by_the_bytes_it_takes_on_the_record(tmp_path, line):
    (tmp_path / "long.txt").write_text(f"{line}\n" * 3000, encoding="utf-8")

    (result,) = await _results(tmp_path, ("read_file", ["long.txt"]))

    assert result.output.startswith(f"1\t{line}\n")
    assert "read_file('long.txt', " in result.output
    assert result.output.endswith(" for the rest")
    assert "too large to inline" not in result.output
    assert "narrow the request" not in result.output
    assert len(result.output.encode("utf-8")) <= CAP_BYTES
    assert len(canonical_bytes(result.output)) <= CAP_BYTES


@requires_sips
@pytest.mark.timeout(20)
async def test_the_pixels_of_an_image_are_kept_beside_the_record(tmp_path):
    image = tmp_path / "red.png"
    image.write_bytes(_red_png(32, 16))

    await _results(tmp_path, ("read_image", ["red.png"]))

    (output,) = [
        frame["payload"]["output"]
        for frame in read_record(tmp_path / "run")
        if frame["kind"] == "ToolResult"
    ]
    blob = BlobRef(sha256=output["$blob"], bytes=output["bytes"])
    assert set(output) == {"$blob", "bytes", "width", "height"}
    assert output["$blob"].startswith("sha256:")
    assert "PNG" not in str(output)
    assert (output["width"], output["height"]) == (32, 16)
    assert BlobStore(tmp_path / "run").get(blob) == image.read_bytes()


@pytest.mark.timeout(30)
async def test_the_lines_of_a_command_are_recorded_before_its_result(tmp_path):
    command = "echo one; sleep 0.2; echo two; sleep 0.2; printf 'tail-no-newline'"

    (result,) = await _results(tmp_path, ("bash", [command]))

    frames = [
        frame
        for frame in read_record(tmp_path / "run")
        if frame["kind"] in {"ToolProgress", "ToolResult"}
    ]
    progress = recorded(tmp_path / "run", ToolProgress)
    assert progress == [
        ToolProgress("c0", "bash", 0, "one\n", 0),
        ToolProgress("c0", "bash", 0, "two\n", 4),
        ToolProgress("c0", "bash", 0, "tail-no-newline", 8, eof=True),
    ]
    assert [frame["kind"] for frame in frames] == ["ToolProgress"] * 3 + ["ToolResult"]
    assert {frame["producer"]["kind"] for frame in frames} == {"tool"}
    assert result.output["stdout"] == "".join(piece.chunk for piece in progress)


@pytest.mark.timeout(30)
async def test_a_command_that_ends_its_last_line_reports_its_end_by_itself(tmp_path):
    command = "echo one; sleep 0.05; echo two; sleep 0.05; echo three"
    (result,) = await _results(tmp_path, ("bash", [command]))

    progress = recorded(tmp_path / "run", ToolProgress)
    chunks = [piece for piece in progress if not piece.eof]
    ends = [piece for piece in progress if piece.eof]
    assert len(chunks) >= 3
    assert len(ends) == 1
    assert ends[0].chunk == ""
    offset = 0
    for piece in chunks:
        assert piece.offset == offset
        offset += len(piece.chunk)
    stdout = "".join(piece.chunk for piece in chunks)
    assert result.output["stdout"] == stdout
    assert all(line in stdout for line in ("one\n", "two\n", "three\n"))
    assert {
        frame["producer"]["kind"]
        for frame in read_record(tmp_path / "run")
        if frame["kind"] == "ToolProgress"
    } == {"tool"}


@pytest.mark.timeout(30)
async def test_a_tool_is_told_of_its_call_and_its_run(tmp_path):
    told = {}

    def probe(arguments, context):
        assert isinstance(context, ToolContext)
        told["call"] = context.call_id
        told["root"] = context.record_root
        told["is_this_run"] = (
            context.runtime is CURRENT_RUNTIME.get() is not None
            and context.record_root == str(current_record_root())
        )
        context.report_progress("ab", offset=0, eof=False)
        context.report_progress("cde", offset=2, eof=False)
        return "ok"

    await _loop({"probe": Tool("probe", "probe()", False, probe)}, ("probe", [])).run(tmp_path)

    assert told == {"call": "c0", "root": str(tmp_path), "is_this_run": True}
    assert recorded(tmp_path, ToolProgress) == [
        ToolProgress("c0", "probe", 0, "ab", 0),
        ToolProgress("c0", "probe", 0, "cde", 2),
    ]

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that glob and read_file cap their output and that an image is stored as a blob."""

import pytest

from substrate.encoding import canonical_bytes
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from tests.support.host_tools import requires_sips
from tests.support.tool_loop import SUITE, scripted_loop


def test_glob_caps_and_reports_a_huge_match(tmp_path):
    for i in range(250):
        (tmp_path / f"f{i}.py").write_text("", encoding="utf-8")
    from substrate.tools.tool_arguments import decode_arguments

    glob = SUITE["glob"]
    hits = glob.run(decode_arguments(glob, ["**/*.py", str(tmp_path)]))
    assert len(hits) == 201 and "more" in hits[-1]


@pytest.mark.timeout(20)
async def test_read_file_byte_cap_truncates_and_appends_the_same_pagination_marker(tmp_path):
    big = tmp_path / "big.txt"
    big.write_text(
        "".join(f"the quick brown fox jumped {i}\n" for i in range(3000)), encoding="utf-8"
    )

    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("read_file", [str(big)])],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    tr = next(e for e in envs if e["kind"] == "ToolResult")
    out = tr["payload"]["output"]
    assert "too large to inline" not in out
    assert "narrow the request" not in out
    assert "read_file(" in out and "for the rest" in out
    assert "1\tthe quick brown fox" in out
    assert len(out.encode("utf-8")) <= 48_000


@pytest.mark.timeout(20)
@pytest.mark.parametrize("line", ["\u6587" * 60, '"\\\t' * 30])
async def test_a_read_is_capped_by_the_bytes_it_takes_on_the_record(tmp_path, line):
    wide = tmp_path / "wide.txt"
    wide.write_text(f"{line}\n" * 1500, encoding="utf-8")
    await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE, deterministic=False, max_steps=4, script=[("read_file", [str(wide)])]
        )
    )
    result = next(e for e in read_record(tmp_path / "run") if e["kind"] == "ToolResult")
    output = result["payload"]["output"]
    assert "for the rest" in output
    assert len(canonical_bytes(output)) <= 48_000


@pytest.mark.timeout(20)
async def test_a_huge_tool_output_cannot_wedge_the_loop(tmp_path):
    big = tmp_path / "repo"
    big.mkdir()
    for i in range(250):
        (big / f"m{i}.py").write_text("x = 1\n", encoding="utf-8")
    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("glob", ["**/*.py", str(big)])],
        )
    )
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    assert not [e for e in envs if e["kind"] == "substrate.PredicateQuarantined"]
    assert not [e for e in envs if e["kind"] == "substrate.ProducerFailed"]
    tr = next(e for e in envs if e["kind"] == "ToolResult")
    assert "step" in tr["payload"] and "$blob" not in tr["payload"]


@requires_sips
@pytest.mark.timeout(20)
async def test_read_image_stores_pixels_in_blob_not_inline(tmp_path):
    import struct
    import zlib

    from substrate.record.blobstore import BlobStore
    from substrate.event import BlobRef

    def _chunk(tag: bytes, data: bytes) -> bytes:
        body = tag + data
        return (
            struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
        )

    def _png(w: int, h: int) -> bytes:
        ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
        raw = b"".join(b"\x00" + b"\xff\x00\x00" * w for _ in range(h))
        return (
            b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw))
            + _chunk(b"IEND", b"")
        )

    img = tmp_path / "r.png"
    img.write_bytes(_png(32, 16))

    result = await Runtime(tmp_path / "run").run(
        scripted_loop(
            tools=SUITE,
            deterministic=False,
            max_steps=4,
            script=[("read_image", [str(img)])],
        )
    )
    assert result.status == "finalised"

    raw = [e for e in read_record(tmp_path / "run") if e["kind"] == "ToolResult"][0]
    out = raw["payload"]["output"]
    assert set(out.keys()) == {"$blob", "bytes", "width", "height"}
    assert out["$blob"].startswith("sha256:")
    assert out["width"] == 32 and out["height"] == 16
    assert "PNG" not in str(out)

    blob = BlobStore(tmp_path / "run").get(BlobRef(sha256=out["$blob"], bytes=out["bytes"]))
    assert blob == img.read_bytes()

# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that store an image file or a web page's screenshot in the run record."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.record.blobstore import BlobStore
from substrate.tools.tool import ToolContext
from substrate.tools.utils import resolve_path


class ReadImage(Struct, frozen=True):
    path: str


class FetchUrlImage(Struct, frozen=True):
    url: str


def read_image(root: Path, args: ReadImage, ctx: ToolContext | None = None) -> dict[str, Any]:
    path = resolve_path(root, args.path)
    probe = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    width: int | None = None
    height: int | None = None
    for line in probe.stdout.splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "pixelWidth":
            width = int(value.strip())
        elif key.strip() == "pixelHeight":
            height = int(value.strip())
    if probe.returncode != 0 or width is None or height is None:
        raise ValueError(f"read_image: {path} is not an image (sips could not read it)")

    tmp: str | None = None
    try:
        if width > 1568 or height > 1568:
            fd, tmp = tempfile.mkstemp(suffix=".png")
            os.close(fd)
            subprocess.run(
                ["sips", "-Z", "1568", str(path), "--out", tmp],
                check=True,
                capture_output=True,
            )
            data = Path(tmp).read_bytes()
            reprobe = subprocess.run(
                ["sips", "-g", "pixelWidth", "-g", "pixelHeight", tmp],
                capture_output=True,
                text=True,
                check=False,
            )
            width = height = None
            for line in reprobe.stdout.splitlines():
                key, _, value = line.partition(":")
                if key.strip() == "pixelWidth":
                    width = int(value.strip())
                elif key.strip() == "pixelHeight":
                    height = int(value.strip())
            if width is None or height is None:
                raise ValueError(f"read_image: {path} is not an image (sips could not read it)")
        else:
            data = path.read_bytes()

        rec_root = (
            Path(ctx.record_root) if ctx is not None and ctx.record_root is not None else None
        )
        if rec_root is None:
            raise RuntimeError("read_image: no active run record (the tool runs outside a run)")
        ref = BlobStore(rec_root).put(data)
        return {"$blob": ref.sha256, "bytes": ref.bytes, "width": width, "height": height}
    finally:
        if tmp is not None:
            os.unlink(tmp)


def fetch_url_image(
    root: Path, args: FetchUrlImage, ctx: ToolContext | None = None
) -> dict[str, Any]:
    url = str(args.url)
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError(f"fetch_url_image takes an http(s) URL, not {url!r}")

    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not Path(chrome).exists():
        raise RuntimeError(
            "fetch_url_image: Google Chrome not found at /Applications/Google Chrome.app"
        )

    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            f"--screenshot={tmp}",
            "--window-size=1440,900",
            url,
        ]
        r = subprocess.run(cmd, check=False, capture_output=True, timeout=60)
        if r.returncode != 0:
            cmd2 = [
                chrome,
                "--headless=new",
                "--disable-gpu",
                f"--screenshot={tmp}",
                "--window-size=1440,900",
                url,
            ]
            subprocess.run(cmd2, check=True, capture_output=True, timeout=60)
        return read_image(root, ReadImage(tmp), ctx)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

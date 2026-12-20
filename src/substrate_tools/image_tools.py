# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that store an image file or a web page's screenshot in the run record."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.record.blobstore import BlobStore
from substrate_tools.tool import ToolContext
from substrate_tools.utils import resolve_path

_LONGEST_SIDE_PIXELS = 1568
_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
_CHROME_SECONDS = 60


class ReadImage(Struct, frozen=True):
    path: str


class FetchUrlImage(Struct, frozen=True):
    url: str


def read_image(root: Path, args: ReadImage, ctx: ToolContext | None = None) -> dict[str, Any]:
    path = resolve_path(root, args.path)
    size = _image_size(path, asked_for=path)
    if max(size) <= _LONGEST_SIDE_PIXELS:
        return _stored(path.read_bytes(), size, ctx)
    with tempfile.TemporaryDirectory() as folder:
        scaled = Path(folder) / "scaled.png"
        _scale(path, scaled)
        return _stored(scaled.read_bytes(), _image_size(scaled, asked_for=path), ctx)


def _image_size(image: Path, *, asked_for: Path) -> tuple[int, int]:
    probe = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(image)],
        capture_output=True,
        text=True,
        check=False,
    )
    pixels: dict[str, int] = {}
    for line in probe.stdout.splitlines():
        key, _, value = line.partition(":")
        if key.strip() in ("pixelWidth", "pixelHeight"):
            pixels[key.strip()] = int(value.strip())
    if probe.returncode != 0 or len(pixels) < 2:
        raise ValueError(f"read_image: {asked_for} is not an image (sips could not read it)")
    return pixels["pixelWidth"], pixels["pixelHeight"]


def _scale(image: Path, scaled: Path) -> None:
    subprocess.run(
        ["sips", "-Z", str(_LONGEST_SIDE_PIXELS), str(image), "--out", str(scaled)],
        check=True,
        capture_output=True,
    )


def _stored(image: bytes, size: tuple[int, int], context: ToolContext | None) -> dict[str, Any]:
    if context is None or context.record_root is None:
        raise RuntimeError("read_image: no active run record (the tool runs outside a run)")
    blob = BlobStore(Path(context.record_root)).put(image)
    width, height = size
    return {"$blob": blob.sha256, "bytes": blob.bytes, "width": width, "height": height}


def fetch_url_image(
    root: Path, args: FetchUrlImage, ctx: ToolContext | None = None
) -> dict[str, Any]:
    url = str(args.url)
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"fetch_url_image takes an http(s) URL, not {url!r}")
    if not Path(_CHROME).exists():
        raise RuntimeError(
            "fetch_url_image: Google Chrome not found at /Applications/Google Chrome.app"
        )
    with tempfile.TemporaryDirectory() as folder:
        screenshot = Path(folder) / "page.png"
        _capture(url, screenshot)
        return read_image(root, ReadImage(str(screenshot)), ctx)


def _capture(url: str, screenshot: Path) -> None:
    first = subprocess.run(
        _chrome_command("--headless", url, screenshot),
        check=False,
        capture_output=True,
        timeout=_CHROME_SECONDS,
    )
    if first.returncode != 0:
        subprocess.run(
            _chrome_command("--headless=new", url, screenshot),
            check=True,
            capture_output=True,
            timeout=_CHROME_SECONDS,
        )


def _chrome_command(headless: str, url: str, screenshot: Path) -> list[str]:
    return [
        _CHROME,
        headless,
        "--disable-gpu",
        f"--screenshot={screenshot}",
        "--window-size=1440,900",
        url,
    ]

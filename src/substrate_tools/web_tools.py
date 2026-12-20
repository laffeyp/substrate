# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the `web_fetch` tool, which returns the start of a URL's response body, decoded."""

from __future__ import annotations

import urllib.parse
import urllib.request

from msgspec import Struct

from substrate_tools.tool import ToolContext

WEB_FETCH_MAX_BYTES = 48_000
_TIMEOUT_SECONDS = 20


class WebFetch(Struct, frozen=True):
    url: str


def web_fetch(args: WebFetch, ctx: ToolContext | None = None) -> str:
    url = str(args.url)
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"web_fetch takes an http(s) URL, not {url!r}")
    request = urllib.request.Request(url, headers={"User-Agent": "substrate-tool-loop"})  # noqa: S310 — scheme checked above
    with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as page:  # noqa: S310 — scheme checked above
        text: str = page.read(WEB_FETCH_MAX_BYTES).decode("utf-8", "replace")
        length = _stated_length(page.headers.get("Content-Length"))
    if length <= WEB_FETCH_MAX_BYTES:
        return text
    return f"{text}\n… [page is {length} bytes; web_fetch returns the first {WEB_FETCH_MAX_BYTES}]"


def _stated_length(header: str | None) -> int:
    try:
        return int(header or 0)
    except ValueError:
        return 0

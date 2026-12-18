# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the `web_fetch` tool, which returns the start of a URL's response body, decoded."""

from __future__ import annotations

import urllib.parse
import urllib.request

from msgspec import Struct

from substrate.tools.tool import ToolContext

WEB_FETCH_MAX_BYTES = 48000


class WebFetch(Struct, frozen=True):
    url: str


def web_fetch(a: WebFetch, ctx: ToolContext | None = None) -> str:
    url = str(a.url)
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"web_fetch takes an http(s) URL, not {url!r}")
    req = urllib.request.Request(url, headers={"User-Agent": "substrate-tool-loop"})  # noqa: S310 — scheme checked above
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 — scheme checked above
        body: str = r.read(WEB_FETCH_MAX_BYTES).decode("utf-8", "replace")
        length = getattr(r, "headers", {}).get("Content-Length") if hasattr(r, "headers") else None
        if length is not None:
            try:
                total = int(length)
            except (TypeError, ValueError):
                total = 0
            if total > WEB_FETCH_MAX_BYTES:
                body += (
                    f"\n… [page is {total} bytes; web_fetch returns the first "
                    f"{WEB_FETCH_MAX_BYTES}]"
                )
        return body

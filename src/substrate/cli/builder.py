# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate builder`."""

from __future__ import annotations

from substrate.cli import _daemon as daemon_client
from . import main
from ._common import (
    _err,
)


@main.command("builder")
def builder() -> None:
    """Open the substrate studio in the default browser.

    Looks for `~/.substrate/studio.html` first; if absent, prints the URL
    the running daemon serves at `/studio.html` (piece G ships the file).
    """
    import subprocess
    import sys as _sys

    from substrate.kernel.constants import substrate_home

    studio = substrate_home() / "studio.html"
    if studio.exists():
        opener = "open" if _sys.platform == "darwin" else "xdg-open"
        subprocess.run([opener, str(studio)], check=False)
        _err.print(f"[builder] opened {studio}")
        return

    try:
        _host, _port = daemon_client.tcp_host_port()
        _err.print(
            f"[builder] no {studio} on disk; if the daemon is running, "
            f"open http://{_host}:{_port}/studio.html in your browser"
        )
    except Exception:  # noqa: BLE001 — env-var read for daemon TCP tuple; any failure means no daemon config.
        _err.print(f"[builder] no {studio} on disk; start the daemon and open /studio.html")

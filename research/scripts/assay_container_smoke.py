# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that a flask-4045 container runs, has no network, and shows an edit in its diff.

Usage:
    uv run python research/scripts/assay_container_smoke.py

It takes no arguments and needs Docker. It exits 0 when every check holds and 3 when one fails,
and raises when the container does not start.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.container import ContainerWorkspace  # noqa: E402

IID = "pallets__flask-4045"


def main() -> None:
    with ContainerWorkspace(IID) as ws:
        print("container up. checks:", flush=True)

        rc, ver = ws.exec("python -c 'import flask; print(flask.__version__)'")
        print(f"  env: rc={rc} flask={ver.strip()!r} (deps installed in the image)", flush=True)

        _, net = ws.exec(
            "curl -sS --max-time 5 https://pypi.org >/dev/null 2>&1 && echo HAS_NET || echo NO_NET"
        )
        print(f"  network: {net.strip()} (expect NO_NET — --network none lockdown)", flush=True)

        baseline = ws.diff()
        print(
            f"  baseline diff length: {len(baseline)} (expect ~0 — clean /testbed, no build-artifact noise)",
            flush=True,
        )

        src = ws.read_file("src/flask/blueprints.py")
        print(f"  read src/flask/blueprints.py: {len(src)} chars (expect >0)", flush=True)

        ws.write_file("src/flask/blueprints.py", src + "\n# smoke-edit\n")
        patch = ws.diff()
        ok = "# smoke-edit" in patch and "src/flask/blueprints.py" in patch
        print(f"  after edit, diff captures it: {ok} ({len(patch)}b)", flush=True)

        passed = rc == 0 and "NO_NET" in net and len(baseline) == 0 and ok
        print(f"\n=== CONTAINER SMOKE: {'PASS' if passed else 'FAIL'} ===", flush=True)
        sys.exit(0 if passed else 3)


if __name__ == "__main__":
    main()

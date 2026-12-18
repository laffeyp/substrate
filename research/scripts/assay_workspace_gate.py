# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the gold flask-4045 patch, taken through the workspace diff, grades as resolved.

Usage:
    uv run python research/scripts/assay_workspace_gate.py

It takes no arguments and needs the `swebench` extra, git and Docker. It exits 0 when the patch
resolves, 2 when the gold patch does not apply, and 3 when the patch does not resolve.
"""

import subprocess
import sys
from pathlib import Path

from datasets import load_dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.harness import grade_patch  # noqa: E402
from research.swebench.workspace import host_clone, workspace_diff  # noqa: E402

IID = "pallets__flask-4045"


def main() -> None:
    inst = next(
        x
        for x in load_dataset("princeton-nlp/SWE-bench_Lite", split="test")
        if x["instance_id"] == IID
    )
    print("cloning at base_commit (host_clone)...", flush=True)
    clone = host_clone(f"https://github.com/{inst['repo']}", inst["base_commit"])

    p = subprocess.run(
        ["git", "-C", clone, "apply"], input=inst["patch"], text=True, capture_output=True
    )
    if p.returncode != 0:
        print("git apply of gold failed:\n" + p.stderr[-800:], flush=True)
        sys.exit(2)

    patch = workspace_diff(clone)
    print(
        f"workspace_diff produced {len(patch)}b; touches: "
        f"{[ln[6:] for ln in patch.splitlines() if ln.startswith('+++ b/')]}",
        flush=True,
    )

    print("grading via the official harness (Docker; slow)...", flush=True)
    resolved = grade_patch(
        IID,
        patch,
        report_root=Path("process/runs/assays/ws_gate"),
        dataset_name="princeton-nlp/SWE-bench_Lite",
    )
    print(
        f"\n=== STEP-1 GATE: {'PASS' if resolved else 'FAIL'} "
        f"(gold via workspace_diff -> resolved={resolved}) ===",
        flush=True,
    )
    sys.exit(0 if resolved else 3)


if __name__ == "__main__":
    main()

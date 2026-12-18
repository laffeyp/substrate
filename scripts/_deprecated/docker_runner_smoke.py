# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the flask blueprint tests in the live flask-4045 image with the gold patch applied.

Usage, from the repository root, with Docker running:
    PYTHONPATH=. uv run --extra swebench python scripts/_deprecated/docker_runner_smoke.py

It takes no arguments and exits 2 when the image cannot be pulled.
"""

import subprocess
import sys

from datasets import load_dataset

from research.swebench.solver.docker_test_runner import DockerTestRunner, instance_image
from research.swebench.solver.select_execution import regression_passed

IID = "pallets__flask-4045"


def main() -> None:
    d = load_dataset("princeton-nlp/SWE-bench_Lite", split="test")
    inst = next(x for x in d if x["instance_id"] == IID)
    img = instance_image(IID)
    print(f"image: {img}\npulling (slow, ~GB under emulation)...", flush=True)
    pull = subprocess.run(
        ["docker", "pull", "--platform", "linux/amd64", img], capture_output=True, text=True
    )
    if pull.returncode != 0:
        print("pull FAILED:\n" + pull.stderr[-1500:], flush=True)
        sys.exit(2)
    print("pulled. running flask's blueprint tests with the gold patch applied...", flush=True)
    runner = DockerTestRunner(img, timeout=1200)
    rc, out = runner.run(inst["patch"], "python -m pytest tests/test_blueprints.py -q")
    print(f"\nrc={rc}\n--- tail ---\n{out[-1800:]}", flush=True)
    print(
        f"\nregression_passed = {regression_passed(rc, out)}  (the runner ran flask's tests in-container)",
        flush=True,
    )


if __name__ == "__main__":
    main()

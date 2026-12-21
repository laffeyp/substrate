# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exercise the wheel from a clean environment outside the library and UI checkouts."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest


def _run(*command: str, cwd: Path, environment: dict[str, str]) -> str:
    result = subprocess.run(
        command, cwd=cwd, env=environment, text=True, capture_output=True, timeout=60
    )
    if result.returncode:
        pytest.fail(
            f"{command[:2]!r} exited {result.returncode}\n{result.stdout}\n{result.stderr}",
            pytrace=False,
        )
    return result.stdout


_PROBE = """
import importlib
import importlib.metadata
import importlib.util
import json
import sys
import sysconfig
from pathlib import Path

import substrate
from example_topologies.prompts import prompt_environment
from substrate import RUN_FINALISED, RUN_STARTED, read_first_envelope, read_last_envelope
from substrate_language_models.token_count import count_tokens
from example_topologies.code_review.ci_configuration import RECORDS

RECORD = RECORDS / "ci_mode.record"
checkouts = Path(sys.argv[1])
site_packages = Path(sysconfig.get_path("purelib")).resolve()
origin = Path(substrate.__file__).resolve()
assert site_packages.is_relative_to(Path(sys.prefix).resolve())
assert origin.is_relative_to(site_packages), origin
assert sys.prefix != sys.base_prefix
assert not Path.cwd().resolve().is_relative_to(checkouts)
assert all(entry and not Path(entry).resolve().is_relative_to(checkouts) for entry in sys.path)
assert all(Path(entry).resolve() != Path.cwd().resolve() for entry in sys.path)

for name in ("best_of_n_verified", "fanout_review", "research_sweep"):
    module = importlib.import_module(f"example_topologies.{name}")
    assert Path(module.__file__).resolve().is_relative_to(site_packages), module.__file__
for name in ("best_of_n_verified", "research_sweep"):
    assert prompt_environment(f"example_topologies.{name}").list_templates(), name
assert importlib.util.find_spec("examples") is None
for name in ("cli", "evaluation", "examples", "installation", "models", "testing_support", "tools", "topologies"):
    assert importlib.util.find_spec(f"substrate.{name}") is None, name
assert count_tokens("A packaged tokenizer.") > 0

assert RECORD.resolve().is_relative_to(site_packages), RECORD
assert (RECORD / "manifest.json").is_file(), RECORD
first = read_first_envelope(RECORD)
last = read_last_envelope(RECORD)
assert first and first["kind"] == RUN_STARTED, RECORD
assert last and last["kind"] == RUN_FINALISED, RECORD

assert importlib.util.find_spec("substrate.language") is None
for name in (
    "daemon",
    "launch",
    "orchestration",
    "server",
    "substrate_ui",
    "topologies",
):
    assert importlib.util.find_spec(name) is None, name
assert "substrate-ui" not in {
    dist.metadata["Name"].lower().replace("_", "-") for dist in importlib.metadata.distributions()
}

print(json.dumps({"record": str(RECORD)}))
"""

_REVIEW = """
from example_topologies.code_review.ci_configuration import ci_mode_topology

topology = ci_mode_topology()
"""


@pytest.mark.timeout(180)
def test_installed_public_examples(tmp_path: Path) -> None:
    repository = Path(__file__).resolve().parents[1]
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("PYTHON") and key not in {"VIRTUAL_ENV", "__PYVENV_LAUNCHER__"}
    }
    environment.update(
        PYTHONSAFEPATH="1", PYTHONNOUSERSITE="1", SUBSTRATE_HOME=str(tmp_path / "home")
    )

    wheels = tmp_path / "wheels"
    _run(
        "uv",
        "build",
        "--offline",
        "--wheel",
        "--python",
        sys.executable,
        "--out-dir",
        str(wheels),
        str(repository),
        cwd=tmp_path,
        environment=environment,
    )
    (wheel,) = wheels.glob("substrate_kernel-*.whl")
    constraints = tmp_path / "constraints.txt"
    _run(
        "uv",
        "export",
        "--offline",
        "--locked",
        "--no-dev",
        "--no-emit-project",
        "--extra",
        "examples",
        "--no-hashes",
        "--project",
        str(repository),
        "--output-file",
        str(constraints),
        cwd=tmp_path,
        environment=environment,
    )
    venv = tmp_path / "venv"
    _run(
        sys.executable,
        "-I",
        "-m",
        "venv",
        "--without-pip",
        str(venv),
        cwd=tmp_path,
        environment=environment,
    )
    python = venv / "bin" / "python"
    _run(
        "uv",
        "pip",
        "install",
        "--offline",
        "--python",
        str(python),
        "--constraints",
        str(constraints),
        f"{wheel}[examples]",
        cwd=tmp_path,
        environment=environment,
    )
    paths = json.loads(
        _run(
            str(python),
            "-I",
            "-c",
            _PROBE,
            str(repository.parent),
            cwd=tmp_path,
            environment=environment,
        )
    )

    cli = str(venv / "bin" / "substrate")
    module = tmp_path / "review.py"
    module.write_text(_REVIEW, encoding="utf-8")
    fresh = tmp_path / "review.record"
    output = _run(
        cli,
        "run",
        "--topology-module",
        f"{module}:topology",
        "--root",
        str(fresh),
        "--strict",
        cwd=tmp_path,
        environment=environment,
    )
    assert output.strip() == str(fresh)
    for record in (str(fresh), paths["record"]):
        output = _run(cli, "replay", record, "--level", "2", cwd=tmp_path, environment=environment)
        assert "[OK] Level 2 replay successful." in output
        assert "Decisions verified:" in output

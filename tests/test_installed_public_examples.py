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
import importlib.resources
import importlib.util
import json
import sys
import sysconfig
import tomllib
from pathlib import Path

import substrate
from substrate import RUN_FINALISED, RUN_STARTED, Topology, read_first_envelope, read_last_envelope
from substrate.examples import ci_configurations
from substrate.models.token_count import count_tokens
from substrate.topologies.code_review.ci_configuration import RECORD

checkouts = Path(sys.argv[1])
site_packages = Path(sysconfig.get_path("purelib")).resolve()
origin = Path(substrate.__file__).resolve()
assert site_packages.is_relative_to(Path(sys.prefix).resolve())
assert origin.is_relative_to(site_packages), origin
assert sys.prefix != sys.base_prefix
assert not Path.cwd().resolve().is_relative_to(checkouts)
assert all(entry and not Path(entry).resolve().is_relative_to(checkouts) for entry in sys.path)
assert all(Path(entry).resolve() != Path.cwd().resolve() for entry in sys.path)

for name in (
    "best_of_n_verified",
    "code_evolution",
    "conversation.score",
    "fanout_review",
    "research_sweep",
    "spec_references.walkthrough",
    "tool_loop.calculator",
):
    module = importlib.import_module(f"substrate.examples.{name}")
    assert Path(module.__file__).resolve().is_relative_to(site_packages), module.__file__

examples = importlib.resources.files("substrate.examples")
manifests = examples.joinpath("manifests")
for name in ("best_of_n_verified", "code_review", "research_sweep"):
    manifest = manifests.joinpath(f"{name}.manifest.toml")
    bundle = manifests.joinpath(f"{name}.bundle")
    template = examples.joinpath("templates", f"{name}.tmpl.md")
    assert tomllib.loads(manifest.read_text(encoding="utf-8"))["name"] == name
    bundle_info = bundle.joinpath("bundle.toml").read_text(encoding="utf-8")
    assert tomllib.loads(bundle_info)["bundle"]["name"] == name
    for prompt in ("methodology.md", "style.md"):
        assert bundle.joinpath(prompt).read_text(encoding="utf-8").strip(), (name, prompt)
    assert bundle.joinpath("per-turn.md").is_file() == (name == "code_review"), name
    assert template.read_text(encoding="utf-8").strip()
assert count_tokens("A packaged tokenizer.") > 0

assert len(ci_configurations.CI_CONFIGURATIONS) == 10
records = [RECORD, ci_configurations.record_path("tool_loop")]
for name, factory in ci_configurations.CI_CONFIGURATIONS.items():
    assert isinstance(factory(), Topology), name
    records.append(ci_configurations.record_path(name))
for record in records:
    assert record.resolve().is_relative_to(site_packages), record
    assert (record / "manifest.json").is_file(), record
    first = read_first_envelope(record)
    last = read_last_envelope(record)
    assert first and first["kind"] == RUN_STARTED, record
    assert last and last["kind"] == RUN_FINALISED, record

assert importlib.util.find_spec("substrate.language") is None
for name in ("daemon", "launch", "orchestration", "server", "substrate_ui", "topologies"):
    assert importlib.util.find_spec(name) is None, name
assert "substrate-ui" not in {
    dist.metadata["Name"].lower().replace("_", "-") for dist in importlib.metadata.distributions()
}

module = Path(ci_configurations.__file__).resolve()
assert module.is_relative_to(site_packages), module
print(json.dumps({"module": str(module), "record": str(ci_configurations.record_path("debate"))}))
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
        str(wheel),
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
    fresh = tmp_path / "debate.record"
    output = _run(
        cli,
        "run",
        "--topology-module",
        f"{paths['module']}:debate",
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

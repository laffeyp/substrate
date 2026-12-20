---
id: 1003
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1003 — the install test starts a program of its own

*Committed in substrate-ui. It is built after 957 and before 961.*

## scope

`test_installed_substrate_boundary.py` is a test and also the program that the test starts in an interpreter without site-packages. The program becomes `installed_substrate_probe.py`, whose imports stand at its top, below the two lines that give it the installed packages. The test of the refresh script has 166 lines and four subjects. It becomes four tests over one disposable checkout.

## prerequisites

- 1145, 407, 418, 452, 453, 851, 866 (change the test and the script it runs)
- 949, 957 (its place)
- Card 961 needs this one: its program moves every import inside a function to the top of its file. The test file is started by an interpreter that has no `msgspec` and no `substrate` until the file itself has added them.

## context_files

- `../standards/python-form.md`, rules 9, 14, 15 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/scripts/test_installed_substrate_boundary.py`
- `scripts/release/install-local-substrate.sh`
- `tests/support/quit_lock_holder.py`, which sets its environment before it imports

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both tests keep their names. Three are added. Every assertion of today stands in one of them or in the program.
- The program still runs with `-I -S -B`, and finds nothing but what it adds to its path.

## artifact contract

### Files created

- `tests/scripts/installed_substrate_probe.py`
- `tests/scripts/disposable_checkout.py`
- `tests/scripts/test_local_install_is_verified.py`

### Files modified

- `tests/scripts/test_installed_substrate_boundary.py`

### Edits

1. **`tests/scripts/installed_substrate_probe.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs a topology and a session on the installed packages of substrate, and checks that each module
came from there. `test_installed_substrate_boundary.py` starts it with `-I -S -B` and a folder for
its records, so its path holds only what it adds itself, before the imports that need it."""

from __future__ import annotations

import asyncio
import importlib.util
import json
import sys
import sysconfig
import tomllib
from collections.abc import AsyncIterator
from importlib.metadata import distribution
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
UI = HERE.parents[1]
SITE = Path(sysconfig.get_path("purelib")).resolve()
sys.path.extend([str(SITE), str(UI), str(HERE)])

import substrate  # noqa: E402
from disposable_checkout import DISTRIBUTION, package_contents  # noqa: E402
from msgspec import Struct  # noqa: E402
from substrate import Initial, Producer, Runtime, Topology, read_record  # noqa: E402
from substrate_language_models.deterministic_responder import DeterministicResponder  # noqa: E402

from topologies.session.configuration import SessionConfig  # noqa: E402
from topologies.session.events import UserMessage  # noqa: E402
from topologies.session.language_analysis import view  # noqa: E402
from topologies.session.topology import SessionTopology  # noqa: E402

USER_TEXT = "Where is the setting?"
MODEL_TEXT = "The setting is in the configuration file."


class BoundaryMessage(Struct, frozen=True):
    text: str


async def _emit_message(_inputs: object) -> AsyncIterator[BoundaryMessage]:
    yield BoundaryMessage("Installed runtime")


def _checkout() -> Path:
    project = tomllib.loads((UI / "pyproject.toml").read_text())
    pin = project["tool"]["uv"]["sources"][DISTRIBUTION]
    assert not pin.get("editable", False)
    return (UI / pin["path"]).resolve()


def _verify_distribution(checkout: Path, version: str) -> None:
    installed = distribution(DISTRIBUTION)
    metadata = next(
        path for path in installed.files or () if path.as_posix().endswith(".dist-info/METADATA")
    )
    assert Path(installed.locate_file(metadata)).resolve().is_relative_to(SITE)
    assert installed.metadata["Name"] == DISTRIBUTION
    assert installed.read_text("WHEEL")
    provenance = json.loads(installed.read_text("direct_url.json") or "{}")
    url = urlsplit(provenance["url"])
    assert url.scheme == "file" and Path(unquote(url.path)).resolve() == checkout
    assert not provenance["dir_info"].get("editable", False)
    assert installed.version == version
    origin = Path(installed.locate_file("substrate/__init__.py")).resolve()
    assert origin == SITE / "substrate" / "__init__.py"


def _verify_packages(checkout: Path, packages: list[str]) -> None:
    found = importlib.util.find_spec("substrate")
    assert found and found.origin
    assert Path(found.origin).resolve() == SITE / "substrate" / "__init__.py"
    assert Path(substrate.__file__).resolve() == SITE / "substrate" / "__init__.py"
    for path in packages:
        current = package_contents(checkout / path)
        assert current and package_contents(SITE / Path(path).name) == current, (
            f"The installed {Path(path).name} differs from the UI pin. "
            "Refresh it with scripts/release/install-local-substrate.sh."
        )


async def _run_a_topology(root: Path) -> None:
    producer = Producer(_emit_message, (BoundaryMessage,), deterministic=True)
    topology = Topology(producers=(producer,), initial=(Initial(producer, {}),))
    assert (await topology.run(root, persistent=True)).status == "finalised"
    messages = [event for event in read_record(root) if event["kind"] == "BoundaryMessage"]
    assert [message["payload"] for message in messages] == [{"text": "Installed runtime"}]


async def _run_a_session(root: Path, workspace: Path) -> None:
    assert Path(view.__file__).resolve().is_relative_to(UI / "topologies" / "session")
    assert importlib.util.find_spec("substrate.language") is None
    message = UserMessage(
        text=USER_TEXT, turn_index=0, assembled_prompt=USER_TEXT, slash_source="chat"
    )
    session = SessionTopology(
        config=SessionConfig(
            driver=DeterministicResponder(menu=[MODEL_TEXT]),
            driver_name="deterministic",
            driver_context_tokens=4096,
            seed="",
            tools={},
            session_id="s_installed_boundary",
            workspace_path=str(workspace),
            language=True,
        )
    )
    result = await Runtime(root, persistent=True).resume(session, resume_event=message)
    assert result.status == "paused"


def _verify_the_session(root: Path) -> None:
    events = list(read_record(root))
    (reply,) = [event for event in events if event["kind"] == "ModelReply"]
    (returned,) = [event for event in events if event["kind"] == "Returned"]
    assert reply["payload"]["text"] == MODEL_TEXT
    assert returned["payload"] == {"turn_index": 0, "reason": "replied", "detail": ""}
    profiles = [event for event in events if event["kind"] == "LanguageProfile"]
    assert [
        (profile["payload"]["stream"], profile["payload"]["pairing"]) for profile in profiles
    ] == [("user", None), ("model", None), ("relation", "final"), ("relation", "turn")]
    assert all(reply["seq"] < profile["seq"] < returned["seq"] for profile in profiles)
    language = view.language_view(root)
    for stream, words in (("user", 4), ("model", 7)):
        points = language["lanes"][stream]["words"]["points"]
        assert [(point["turn"], point["value"]) for point in points] == [(0, words)]


def _verify_where_modules_came_from(checkout: Path, packages: list[str]) -> None:
    assert all(entry and not Path(entry).resolve().is_relative_to(checkout) for entry in sys.path)
    installed = {Path(path).name for path in packages}
    for name, module in sys.modules.copy().items():
        package = name.partition(".")[0]
        if package in installed:
            assert Path(str(module.__file__)).resolve().is_relative_to(SITE / package), name


def probe(root: Path) -> None:
    assert sys.flags.isolated and sys.flags.no_site
    environment = (UI / ".venv").resolve()
    assert Path(sys.prefix).resolve() == environment
    assert SITE.is_relative_to(environment)
    checkout = _checkout()
    assert not root.is_relative_to(checkout) and not root.is_relative_to(UI)
    library = tomllib.loads((checkout / "pyproject.toml").read_text())
    packages = library["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]
    _verify_distribution(checkout, library["project"]["version"])
    _verify_packages(checkout, packages)
    asyncio.run(_run_a_topology(root / "basic"))
    asyncio.run(_run_a_session(root / "session", root))
    _verify_the_session(root / "session")
    _verify_where_modules_came_from(checkout, packages)


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve())
```

2. **`tests/scripts/test_installed_substrate_boundary.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the app runs on the substrate installed in its environment: a program that can reach
nothing else runs a topology and a session there."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

PYTHON = Path(__file__).resolve().parents[2] / ".venv" / "bin" / "python"
PROBE = Path(__file__).with_name("installed_substrate_probe.py").resolve()


def test_installed_substrate_runs_a_public_topology_and_a_headless_session(tmp_path: Path) -> None:
    result = subprocess.run(
        [PYTHON, "-I", "-S", "-B", PROBE, tmp_path],
        cwd=tmp_path,
        env={**os.environ, "SUBSTRATE_HOME": str(tmp_path / "home")},
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
```

3. **`tests/scripts/disposable_checkout.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A checkout of substrate and an app with that substrate installed, both made for one test, to run
the refresh script on. A stand-in for `uv` installs nothing, so the script checks what is there."""

from __future__ import annotations

import base64
import csv
import hashlib
import json
import os
import shutil
import subprocess
import venv
from pathlib import Path

UI = Path(__file__).resolve().parents[2]
REFRESH = UI / "scripts" / "release" / "install-local-substrate.sh"
DISTRIBUTION = "substrate-kernel"
INFO = "substrate_kernel-2.0.0.dist-info"
PACKAGES = ("src/substrate", "example_topologies")


def package_contents(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }


def digest(files: dict[str, bytes]) -> str:
    framed = b"".join(
        len(name.encode()).to_bytes(8, "big")
        + name.encode()
        + len(data).to_bytes(8, "big")
        + data
        for name, data in sorted(files.items())
    )
    return hashlib.sha256(framed).hexdigest()


class DisposableCheckout:
    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.root = folder / "substrate"
        self._ui = folder / "ui"
        self._environment = self._ui / ".venv"
        self._script = self._ui / "scripts" / "release" / REFRESH.name
        self._write_checkout()
        self._write_app()
        venv.create(self._environment, with_pip=False, symlinks=True)
        self._site = self._site_folder()
        self.metadata = self._site / INFO
        self._install()
        self._stand_in_for_uv()

    def _write_checkout(self) -> None:
        for package in PACKAGES:
            (self.root / package).mkdir(parents=True)
            (self.root / package / "__init__.py").write_text("value = 'old'\n")
        (self.root / "pyproject.toml").write_text(
            '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n'
            '[project]\nname = "substrate-kernel"\nversion = "2.0.0"\nreadme = "README.md"\n'
            f"[tool.hatch.build.targets.wheel]\npackages = {json.dumps(PACKAGES)}\n"
        )
        (self.root / "README.md").write_text("Fixture package\n")
        (self.root / "LICENSE").write_text("Fixture license\n")

    def _write_app(self) -> None:
        self._script.parent.mkdir(parents=True)
        shutil.copyfile(REFRESH, self._script)
        shutil.copyfile(UI / ".python-version", self._ui / ".python-version")
        (self._ui / "pyproject.toml").write_text(
            '[tool.uv.sources]\nsubstrate-kernel = {path = "../substrate", editable = false}\n'
        )

    def _site_folder(self) -> Path:
        ask = "import sysconfig; print(sysconfig.get_path('purelib'))"
        python = self._environment / "bin" / "python"
        answer = subprocess.check_output([python, "-I", "-c", ask], text=True, timeout=10)
        return Path(answer.strip())

    def _install(self) -> None:
        for package in PACKAGES:
            shutil.copytree(self.root / package, self._site / Path(package).name)
        self.metadata.mkdir()
        (self.metadata / "WHEEL").write_text(
            "Wheel-Version: 1.0\nGenerator: fixture\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        )
        source = {"url": self.root.as_uri(), "dir_info": {}}
        (self.metadata / "direct_url.json").write_text(json.dumps(source))
        self.write_metadata("")

    def write_metadata(self, description: str) -> None:
        (self.metadata / "METADATA").write_text(
            f"Name: {DISTRIBUTION}\nVersion: 2.0.0\n{description}"
        )
        listed = [
            path
            for path in sorted([self._site / "substrate" / "__init__.py", *self.metadata.iterdir()])
            if path.name != "RECORD"
        ]
        with (self.metadata / "RECORD").open("w", newline="") as record:
            writer = csv.writer(record)
            for path in listed:
                data = path.read_bytes()
                checksum = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
                name = path.relative_to(self._site).as_posix()
                writer.writerow([name, f"sha256={checksum.decode()}", len(data)])
            writer.writerow([f"{INFO}/RECORD", "", ""])

    def _stand_in_for_uv(self) -> None:
        uv = self._environment / "bin" / "uv"
        uv.write_text("#!/bin/sh\nexit 0\n")
        uv.chmod(0o755)

    def refresh(self) -> subprocess.CompletedProcess[str]:
        path = f"{self._environment / 'bin'}{os.pathsep}{os.environ['PATH']}"
        return subprocess.run(
            ["bash", self._script],
            env={**os.environ, "PATH": path},
            capture_output=True,
            text=True,
            timeout=10,
        )

    def stamp(self) -> bytes:
        stamp = (self._environment / "substrate-install.json").read_bytes()
        assert (self._environment / "substrate-kernel-refresh.json").read_bytes() == stamp
        return stamp

    def inputs(self) -> dict[str, bytes]:
        modules = [f"{package}/__init__.py" for package in PACKAGES]
        names = ["pyproject.toml", "README.md", "LICENSE", *modules]
        return {name: (self.root / name).read_bytes() for name in names}

    def packages(self) -> dict[str, dict[str, bytes]]:
        return {Path(path).name: package_contents(self.root / path) for path in PACKAGES}

    def distribution_files(self) -> dict[str, bytes]:
        installed = {**self.packages(), INFO: package_contents(self.metadata)}
        return {
            f"{folder}/{name}": data
            for folder, files in installed.items()
            for name, data in files.items()
        }
```

4. **`tests/scripts/test_local_install_is_verified.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks what `install-local-substrate.sh` writes of an install, on a disposable checkout: the
contents by their digests, the checkout's commit and no other repository's, and a refusal when the
installed package is older than its source."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from disposable_checkout import PACKAGES, DisposableCheckout, digest, package_contents

IDENTITY = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid")


def _git(root: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *arguments], check=True, capture_output=True, text=True
    ).stdout


@pytest.fixture
def checkout(tmp_path: Path) -> DisposableCheckout:
    made = DisposableCheckout(tmp_path)
    refreshed = made.refresh()
    assert refreshed.returncode == 0, refreshed.stderr
    return made


def test_a_refresh_writes_the_digest_of_every_part(checkout: DisposableCheckout) -> None:
    stamp = json.loads(checkout.stamp())
    packages = {name: digest(files) for name, files in checkout.packages().items()}
    metadata = package_contents(checkout.metadata)
    assert stamp["source_git_revision"] == "unavailable"
    assert stamp["source_input_files"] == sorted(checkout.inputs())
    assert stamp["source_inputs_sha256"] == digest(checkout.inputs())
    assert stamp["source_content_sha256"] == packages["substrate"]
    assert stamp["installed_content_sha256"] == packages["substrate"]
    assert stamp["packages_sha256"] == packages
    assert stamp["installed_metadata_files"] == sorted(metadata)
    assert stamp["installed_metadata_sha256"] == digest(metadata)
    distribution = digest(checkout.distribution_files())
    assert stamp["installed_distribution_content_sha256"] == distribution


def test_a_repository_above_the_checkout_gives_it_no_commit(checkout: DisposableCheckout) -> None:
    stamp = checkout.stamp()
    _git(checkout.folder, "init")
    _git(checkout.folder, *IDENTITY, "commit", "--allow-empty", "-m", "ancestor")
    refreshed = checkout.refresh()
    assert refreshed.returncode == 0, refreshed.stdout + refreshed.stderr
    assert checkout.stamp() == stamp


def test_a_refresh_names_the_commit_and_the_new_metadata(checkout: DisposableCheckout) -> None:
    before = json.loads(checkout.stamp())
    _git(checkout.root, "init")
    _git(checkout.root, "add", ".")
    _git(checkout.root, *IDENTITY, "commit", "-m", "fixture")
    (checkout.root / "README.md").write_text("Updated fixture package metadata\n")
    checkout.write_metadata("\nUpdated description\n")

    refreshed = checkout.refresh()
    assert refreshed.returncode == 0, refreshed.stdout + refreshed.stderr
    after = json.loads(checkout.stamp())
    assert after["source_git_revision"] == _git(checkout.root, "rev-parse", "HEAD").strip()
    assert after["source_inputs_sha256"] == digest(checkout.inputs())
    assert after["installed_metadata_sha256"] == digest(package_contents(checkout.metadata))
    for part in ("source_content_sha256", "installed_content_sha256"):
        assert after[part] == before[part]
    for part in (
        "source_inputs_sha256",
        "installed_metadata_sha256",
        "installed_distribution_content_sha256",
    ):
        assert after[part] != before[part]


def test_refresh_verifier_refuses_stale_package_content(checkout: DisposableCheckout) -> None:
    stamp = checkout.stamp()
    for package in PACKAGES:
        module = checkout.root / package / "__init__.py"
        module.write_text("value = 'new'\n")
        stale = checkout.refresh()
        module.write_text("value = 'old'\n")
        assert stale.returncode == 1, stale.stdout + stale.stderr
        assert f"substrate-kernel content is stale in {Path(package).name}" in stale.stderr
        assert "changed=['__init__.py']" in stale.stderr
        assert checkout.stamp() == stamp
```

`_git` has the form that card 965 looks for. That card makes `tests/support/git_commands.py` and puts its `git` in the place of this copy.

5. The baseline, the format, the new files known to git:

```
perl -ni -e 'print unless m{"substrate-ui/tests/scripts/test_installed_substrate_boundary\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/scripts
git add tests/scripts
```

### Content assertions

- No function imports: `uv run --project . ruff check --isolated --select PLC0415 tests/scripts/installed_substrate_probe.py tests/scripts/test_installed_substrate_boundary.py tests/scripts/disposable_checkout.py tests/scripts/test_local_install_is_verified.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,F401,F811,F821 tests/scripts/installed_substrate_probe.py tests/scripts/test_installed_substrate_boundary.py tests/scripts/disposable_checkout.py tests/scripts/test_local_install_is_verified.py` returns 0
- The baseline is JSON: `uv run --project . python -c 'import json, pathlib; json.loads(pathlib.Path("scripts/checks/baselines/names.json").read_text())'` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_installed_substrate_boundary.py tests/scripts/test_local_install_is_verified.py -q -p no:cacheprovider` returns 0

## observation contract

The program is started in an interpreter without site-packages, runs a topology and a session, and reads both records. The refresh script runs eight times on a disposable checkout. The app's own environment is read and not changed.

## rules

- 9: the program's imports stand at its top, below the lines that let it find them.
- 12: the program and the checkout read a package's files with one function.
- 14: a test, the program it starts and the checkout it is given are three modules.
- 15: the checkout holds its folders, and its methods write them.
- 21: each of the four tests asks one thing of the script.

## done criteria

No file under `tests/` is both a test and the program that the test starts.

## notes

The fixture retains card 1143's interpreter symlink: copying the managed macOS Python executable alone loses its relative shared library. Its environment remains separate; no verification assertion changes.

The program imports substrate before it compares the installed files with the checkout. An install so old that a name is missing stops at that import, and no longer with the line that names the refresh script. The test fails in both cases.

Each of the four tests makes its own checkout. The probe of this group ran the four, on today's script, in 2.4 seconds.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file cut into the program, the checkout and the tests: one concept.

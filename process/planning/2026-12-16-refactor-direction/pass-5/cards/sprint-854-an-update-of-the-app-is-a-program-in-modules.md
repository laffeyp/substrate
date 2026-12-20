---
id: 854
status: pending
phase: 5
pass_kind: functional
---

# Sprint 854 — an update of the app is a program in modules

*Committed in substrate-ui.*

## scope

The Python that `scripts/release/sync-kernel.sh` held in its own text, 540 lines, becomes ten modules in `scripts/release/sync_kernel/`, each for one thing the update does. The shell script stays the command a person runs, and starts them. Every check, refusal, line of output and exit code stays, in its order.

## prerequisites

- 403, 601, 602, 691, 821 (leave the text of the script)
- 851 (puts the script in `scripts/release/`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app", the paragraph on long files
- `WORKING_AGREEMENT.md`, "Comments"
- `scripts/release/sync-kernel.sh`
- `tests/test_sync_kernel.py`, `tests/test_shell_scripts_name_real_modules.py`, `tests/conftest.py`
- `scripts/checks/smallest_test_set.ts`, `PY_SEARCH_ROOTS`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- `bash scripts/release/sync-kernel.sh` takes no argument, reads `SUBSTRATE_APP` and `SUBSTRATE_APPLICATIONS_DIR`, prints what it printed, and exits 0 or 1 as it did.
- The interpreter is the checkout's own, isolated (`-I`), and writes no bytecode (`-B`).
- Every program an update starts finds its standard input at its end, so none can wait for an answer.
- `packaging` is imported after the step that installs it. A `.venv` without it is updated.
- The order stays: the two locks; the clean checkout at its commit; the identity and the signature of the installed app; the install of substrate, the build, the runtime and its stamp; the clean checkout again; the package; the candidate's signature, provenance, content, dependencies and smoke test; the copy beside the installed app, verified; the checkout and the installed app unchanged; the quit; the swap; the installed copy verified and answering.
- A failure before the quit leaves the installed app running and untouched. A failure after it puts the original back and opens it.
- `KERNEL_SOURCE` and `VERIFICATION_BUILD` are written with the bytes they had.
- Each command keeps its words, its environment, its folder and its time limit.

## artifact contract

### Files created

- `scripts/release/sync_kernel/__main__.py`, `exceptions.py`, `commands.py`, `utils.py`, `shipping_inputs.py`, `app_bundle.py`, `kernel_runtime.py`, `runtime_audit.py`, `installed_app.py`, `update.py`

### Files modified

- `scripts/release/sync-kernel.sh`
- `tests/test_sync_kernel.py`, `tests/conftest.py`, `tests/test_shell_scripts_name_real_modules.py`
- `scripts/checks/smallest_test_set.ts`, one line

### Edits

1. **`scripts/release/sync-kernel.sh`**, the whole file. New:

```bash
#!/bin/bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# Rebuild the installed app of this checkout's commit with the substrate beside it, and replace it.
# Run from a terminal outside Substrate. Successful replacement restarts the app.
# SUBSTRATE_APP selects the install name. SUBSTRATE_APPLICATIONS_DIR selects its parent.
set -euo pipefail

repo="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
exec "$repo/.venv/bin/python" -I -B "$repo/scripts/release/sync_kernel" "$repo" "$@" </dev/null
```

2. **`scripts/release/sync_kernel/__main__.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Start an update of the installed app, for `scripts/release/sync-kernel.sh`."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sync_kernel.commands import Commands
from sync_kernel.update import main

if __name__ == "__main__":
    checkout = Path(sys.argv[1])
    main(checkout, sys.argv[2:], Commands(checkout))
```

3. **`scripts/release/sync_kernel/exceptions.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of an update that stops."""


class UpdateError(Exception):
    pass
```

4. **`scripts/release/sync_kernel/commands.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The programs an update runs, each from the app's checkout."""

from __future__ import annotations

import subprocess
from collections.abc import Mapping
from pathlib import Path

from .exceptions import UpdateError


class Commands:
    def __init__(self, checkout: Path) -> None:
        self._checkout = checkout

    def run(
        self,
        *words: str | Path,
        environment: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> None:
        self._execute(words, environment, timeout, None)

    def output_of(
        self,
        *words: str | Path,
        environment: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return self._execute(words, environment, timeout, subprocess.PIPE)

    def _execute(
        self,
        words: tuple[str | Path, ...],
        environment: Mapping[str, str] | None,
        timeout: float | None,
        streams: int | None,
    ) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                words,
                cwd=self._checkout,
                env=environment,
                timeout=timeout,
                check=True,
                text=True,
                errors="surrogateescape",
                stdout=streams,
                stderr=streams,
            )
        except subprocess.CalledProcessError as error:
            details = (error.stderr or error.stdout or "").strip()
            suffix = f": {details}" if details else ""
            command = " ".join(str(word) for word in words[:3] if not str(word).startswith("-"))
            raise UpdateError(f"{command} exited {error.returncode}{suffix}") from error
```

5. **`scripts/release/sync_kernel/utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers the modules of an update share."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .commands import Commands
from .exceptions import UpdateError


def require(condition: object, message: str) -> None:
    if not condition:
        raise UpdateError(message)


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_bytes())


def head_of(commands: Commands, repository: Path) -> str:
    return commands.output_of("git", "-C", repository, "rev-parse", "HEAD").stdout.strip()
```

6. **`scripts/release/sync_kernel/shipping_inputs.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Whether the checkout stands at the commit an update builds, with no change in what ships."""

from __future__ import annotations

from pathlib import Path

from .commands import Commands
from .utils import head_of, require

ROOT_MODULES = ":(top,glob)*.py"
SHIPPING = (
    "topologies",
    "backend",
    "command_line",
    "src",
    "harness",
    "scripts",
    "build",
    "electron-builder.config.js",
    "package.json",
    "package-lock.json",
    ".npmrc",
    ".node-version",
    ".nvmrc",
    ".python-version",
    "pyproject.toml",
    "uv.lock",
    "setup.cfg",
    "mypy.ini",
    "eslint.config.mjs",
    "eslint-suppressions.json",
    "tsconfig.json",
    "vite.config.ts",
    ".gitignore",
    ".gitattributes",
)
GENERATED = (
    "build/python",
    "build/python-native",
    "harness/.scratch",
    "harness/shakeout/.scratch",
)


def require_clean(commands: Commands, checkout: Path, head: str) -> None:
    require(head_of(commands, checkout) == head, "UI HEAD changed during the update")
    paths = (ROOT_MODULES, *SHIPPING)
    tagged = commands.output_of("git", "ls-files", "-vz", "--", *paths).stdout
    require(
        not any(_is_hidden_from_status(entry) for entry in tagged.split("\0")),
        "shipping inputs have skip-worktree or assume-unchanged flags",
    )
    status = commands.output_of(
        "git",
        "status",
        "--porcelain=v1",
        "-z",
        "--untracked-files=all",
        "--ignored=matching",
        "--",
        *paths,
    ).stdout
    changed = [row for row in status.split("\0") if row and not _is_allowed(row)]
    require(not changed, "UI shipping inputs differ from HEAD:\n" + "\n".join(changed))


def _is_hidden_from_status(entry: str) -> bool:
    return entry.startswith(("S ", "s ")) or entry[:1].islower()


def _is_allowed(row: str) -> bool:
    path = row[3:].rstrip("/")
    return row.startswith("!! ") and (not _is_shipping(path) or _is_generated(path))


def _is_shipping(path: str) -> bool:
    first = path.split("/", 1)[0]
    return first in SHIPPING or (first == path and path.endswith(".py"))


def _is_generated(path: str) -> bool:
    return (
        any(path == folder or path.startswith(f"{folder}/") for folder in GENERATED)
        or "__pycache__" in Path(path).parts
        or Path(path).suffix in {".pyc", ".pyo"}
        or Path(path).name == ".DS_Store"
    )
```

7. **`scripts/release/sync_kernel/app_bundle.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What an app bundle says it is, and who signed it."""

from __future__ import annotations

import os
import plistlib
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .commands import Commands
from .utils import require


class AppIdentity:
    def __init__(
        self, install: str, product_name: str, app_id: str, executable_name: str, scheme: str
    ) -> None:
        self.install = install
        self.product_name = product_name
        self.app_id = app_id
        self.executable_name = executable_name
        self.scheme = scheme

    @classmethod
    def from_record(cls, install: str, record: Mapping[str, str]) -> AppIdentity:
        return cls(
            install,
            product_name=record["productName"],
            app_id=record["appId"],
            executable_name=record["executableName"],
            scheme=record["scheme"],
        )


class Signer:
    def __init__(self, name: str) -> None:
        self.name = name

    @property
    def team(self) -> str:
        return self.name[-11:-1]


def properties_of(bundle: Path) -> dict[str, Any]:
    require(bundle.is_dir() and not bundle.is_symlink(), f"expected a complete .app: {bundle}")
    with (bundle / "Contents/Info.plist").open("rb") as info:
        return plistlib.load(info)


def version_parts(value: object) -> tuple[int, ...]:
    message = f"invalid bundle build version: {value!r}"
    require(isinstance(value, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", value), message)
    parts = [int(part) for part in str(value).split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def build_version(
    properties: Mapping[str, Any], identity: AppIdentity, ui_version: str, head: str
) -> tuple[int, ...]:
    for key, expected in (
        ("CFBundleIdentifier", identity.app_id),
        ("CFBundleName", identity.product_name),
        ("CFBundleExecutable", identity.executable_name),
        ("CFBundleShortVersionString", ui_version),
        ("SubstrateUICommit", head),
    ):
        found = properties.get(key)
        require(found == expected, f"{key} mismatch: expected {expected!r}, got {found!r}")
    schemes = {
        scheme
        for url_type in properties.get("CFBundleURLTypes", [])
        for scheme in url_type.get("CFBundleURLSchemes", [])
    }
    require(identity.scheme in schemes, "bundle is missing the selected install's URL scheme")
    return version_parts(properties.get("CFBundleVersion"))


def packaging_signer(commands: Commands, environment: Mapping[str, str]) -> Signer:
    configured = commands.output_of(
        "node",
        "-p",
        "require('./electron-builder.config.js').mac.identity",
        environment=environment,
    ).stdout.strip()
    require(
        re.fullmatch(r".+ \([A-Z0-9]{10}\)", configured),
        "packaging config has no expected Developer ID identity",
    )
    return Signer(configured)


def signed_code_hash(
    commands: Commands, bundle: Path, identity: AppIdentity, signer: Signer
) -> str:
    requirement = f'=anchor apple generic and certificate leaf[subject.OU] = "{signer.team}"'
    commands.run(
        "codesign", "--verify", "--deep", "--strict", "-R", requirement, bundle, timeout=60
    )
    shown = commands.output_of("codesign", "--display", "--verbose=4", bundle, timeout=10)
    lines = (shown.stdout + shown.stderr).splitlines()
    require(f"Identifier={identity.app_id}" in lines, f"unexpected signing identifier: {bundle}")
    require(
        f"Authority=Developer ID Application: {signer.name}" in lines
        and f"TeamIdentifier={signer.team}" in lines,
        f"unexpected Developer ID or TeamIdentifier: {bundle}",
    )
    require(
        any(re.search(r"flags=0x[0-9a-f]+\([^)]*\bruntime\b", line) for line in lines),
        f"signature lacks hardened runtime: {bundle}",
    )
    hashes = [line.removeprefix("CDHash=") for line in lines if line.startswith("CDHash=")]
    require(
        len(hashes) == 1 and re.fullmatch(r"[0-9a-fA-F]+", hashes[0]),
        f"signature has no code directory hash: {bundle}",
    )
    return hashes[0]


def find_candidate(output: Path, identifier: str) -> Path:
    matching = []
    for root, folders, _ in os.walk(output):
        for name in folders[:]:
            if name.endswith(".app"):
                folders.remove(name)
                bundle = Path(root) / name
                if properties_of(bundle).get("CFBundleIdentifier") == identifier:
                    matching.append(bundle)
    require(
        len(matching) == 1, f"expected exactly one candidate for {identifier}, found {matching}"
    )
    return matching[0]
```

8. **`scripts/release/sync_kernel/kernel_runtime.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Which substrate a bundled Python runtime holds, checked against the checkout it came from."""

from __future__ import annotations

import email
import hashlib
import json
import re
import tomllib
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from .commands import Commands
from .utils import head_of, read_json, require

SOURCE_FILE = "KERNEL_SOURCE"
MARKER_FILE = "VERIFICATION_BUILD"


class KernelSource:
    def __init__(
        self,
        commit: str,
        version: str,
        packages_sha256: dict[str, str],
        wheel: str,
        wheel_sha256: str,
    ) -> None:
        self.commit = commit
        self.version = version
        self.packages_sha256 = packages_sha256
        self.wheel = wheel
        self.wheel_sha256 = wheel_sha256

    def to_json(self) -> dict[str, Any]:
        return {
            "commit": self.commit,
            "version": self.version,
            "releasable": False,
            "packages_sha256": self.packages_sha256,
            "wheel": self.wheel,
            "wheel_sha256": self.wheel_sha256,
        }

    @property
    def marker(self) -> str:
        return (
            f"local kernel update verification build: {self.commit} "
            f"wheel sha256={self.wheel_sha256}\n"
        )

    def is_stamped_on(self, runtime: Path) -> bool:
        return (
            read_json(runtime / SOURCE_FILE) == self.to_json()
            and (runtime / MARKER_FILE).read_text() == self.marker
        )


def package_digest(package: Path) -> str:
    require((package / "__init__.py").is_file(), f"substrate package missing: {package}")
    digest = hashlib.sha256()
    for path in sorted(package.rglob("*"), key=lambda path: path.relative_to(package).as_posix()):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        for part in (path.relative_to(package).as_posix().encode(), path.read_bytes()):
            digest.update(len(part).to_bytes(8, "big"))
            digest.update(part)
    return digest.hexdigest()


def site_packages(runtime: Path) -> Path:
    sites = list(runtime.glob("lib/python*/site-packages"))
    require(
        len(sites) == 1 and sites[0].resolve().is_relative_to(runtime.resolve()),
        f"expected one bundled site-packages: {runtime}",
    )
    return sites[0]


def wheel_packages(kernel: Path) -> list[str]:
    project = tomllib.loads((kernel / "pyproject.toml").read_text())
    return project["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"]


def bundled_digests(runtime: Path, packages: Iterable[str]) -> dict[str, str]:
    site = site_packages(runtime)
    return {package: package_digest(site / package) for package in packages}


def installed_wheel(runtime: Path, version: str) -> tuple[str, str]:
    site = site_packages(runtime)
    infos = list(site.glob("substrate_kernel-*.dist-info"))
    require(
        len(infos) == 1 and infos[0].resolve().is_relative_to(site.resolve()),
        f"expected one bundled substrate-kernel dist-info: {runtime}",
    )
    info = infos[0]
    metadata = email.message_from_bytes((info / "METADATA").read_bytes())
    require(
        metadata["Name"] == "substrate-kernel" and metadata["Version"] == version,
        f"unexpected substrate-kernel metadata: {info}",
    )
    require(
        all((info / name).stat().st_size > 0 for name in ("WHEEL", "RECORD")),
        f"incomplete wheel metadata: {info}",
    )
    origin = read_json(info / "direct_url.json")
    address = urlsplit(origin["url"])
    wheel = Path(unquote(address.path)).name
    digest = origin.get("archive_info", {}).get("hashes", {}).get("sha256", "")
    require(
        address.scheme == "file"
        and not address.netloc
        and address.path.startswith("/")
        and wheel.startswith("substrate_kernel-")
        and wheel.endswith(".whl")
        and "dir_info" not in origin
        and "vcs_info" not in origin
        and re.fullmatch(r"[0-9a-f]{64}", digest),
        f"substrate-kernel did not come from a hashed local wheel: {info}",
    )
    require(
        origin["archive_info"].get("hash") in (None, f"sha256={digest}"),
        f"wheel hash records disagree: {info}",
    )
    return wheel, digest


def stamp_runtime(
    commands: Commands, checkout: Path, kernel: Path, runtime: Path, kernel_head: str
) -> KernelSource:
    refresh = read_json(checkout / ".venv/substrate-kernel-refresh.json")
    recorded = read_json(runtime / SOURCE_FILE)
    _require_local_install(checkout, kernel, refresh)
    version = tomllib.loads((kernel / "pyproject.toml").read_text())["project"]["version"]
    require(
        head_of(commands, kernel) == kernel_head == recorded["commit"]
        and version == recorded["version"] == refresh["version"],
        "kernel changed or the runtime did not build the refreshed revision/version",
    )
    local = {Path(path).name: package_digest(kernel / path) for path in wheel_packages(kernel)}
    bundled = bundled_digests(runtime, local)
    require(
        bundled == refresh["packages_sha256"] == local,
        "runtime kernel files differ from the refreshed local source",
    )
    wheel, wheel_sha256 = installed_wheel(runtime, version)
    source = KernelSource(kernel_head, version, bundled, wheel, wheel_sha256)
    (runtime / SOURCE_FILE).write_text(json.dumps(source.to_json(), sort_keys=True) + "\n")
    (runtime / MARKER_FILE).write_text(source.marker)
    return source


def _require_local_install(checkout: Path, kernel: Path, refresh: dict[str, Any]) -> None:
    project = tomllib.loads((checkout / "pyproject.toml").read_text())
    pin = project["tool"]["uv"]["sources"]["substrate-kernel"]
    require(
        (checkout / pin["path"]).resolve() == kernel
        and not pin.get("editable", False)
        and refresh["distribution"] == "substrate-kernel"
        and Path(refresh["selected_source"]) == kernel
        and refresh["editable"] is False,
        "local kernel refresh did not select the non-editable sibling library",
    )
```

9. **`scripts/release/sync_kernel/runtime_audit.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Whether the interpreter inside a signed bundle holds what the app's lock names, and no more."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

from .commands import Commands
from .kernel_runtime import site_packages
from .utils import require

KERNEL = "substrate-kernel"
KERNEL_EXTRAS = ("", "examples", "openai-compat")

type Distribution = tuple[str, str, list[str]]

AUDIT_RUNTIME = """
import importlib.metadata as metadata
import importlib.util
import json
import sys
from pathlib import Path

site = Path(sys.argv[1]).resolve()
if Path(sys.prefix).resolve() != site.parents[2]:
    raise SystemExit("bundled Python is using a different runtime")
spec = importlib.util.find_spec("substrate")
if spec is None or spec.origin is None or Path(spec.origin).resolve() != site / "substrate/__init__.py":
    raise SystemExit("substrate import is outside the bundled site-packages")
import substrate
from substrate_language_models.token_count import count_tokens

if count_tokens("hello world") != 2 or importlib.util.find_spec("pytest") is not None:
    raise SystemExit("bundled kernel imports or dependency exclusions failed")
distributions = []
for dist in metadata.distributions():
    if not Path(str(dist.locate_file(""))).resolve().is_relative_to(site):
        raise SystemExit(f"distribution is outside bundled site-packages: {dist.name}")
    if not dist.name or not dist.version:
        raise SystemExit(f"distribution metadata is missing a name or version: {dist.locate_file('')}")
    distributions.append([dist.name, dist.version, dist.requires or []])
print(json.dumps(distributions))
"""


def audit_runtime(
    commands: Commands, bundle: Path, environment: Mapping[str, str], kernel_version: str
) -> None:
    exported = commands.output_of(
        "uv",
        "export",
        "--frozen",
        "--no-dev",
        "--no-emit-project",
        "--no-emit-package",
        KERNEL,
        "--no-hashes",
        "--format",
        "requirements-txt",
    ).stdout
    expected = {KERNEL: kernel_version, **locked_versions(exported)}
    distributions = _distributions_in(commands, bundle, environment)
    installed: dict[str, str] = {
        canonicalize_name(name): version for name, version, _ in distributions
    }
    require(
        installed == expected and len(installed) == len(distributions),
        f"bundled dependency closure differs from the UI lock: {installed} != {expected}",
    )
    for name, _, dependencies in distributions:
        _require_satisfied(name, dependencies, installed)


def locked_versions(exported: str) -> dict[str, str]:
    versions: dict[str, str] = {}
    for line in exported.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        pin = Requirement(line)
        specifiers = list(pin.specifier)
        require(
            not pin.url
            and len(specifiers) == 1
            and specifiers[0].operator == "=="
            and "*" not in specifiers[0].version,
            f"runtime lock contains an unpinned requirement: {line}",
        )
        if pin.marker is None or pin.marker.evaluate():
            versions[canonicalize_name(pin.name)] = specifiers[0].version
    return versions


def _distributions_in(
    commands: Commands, bundle: Path, environment: Mapping[str, str]
) -> list[Distribution]:
    runtime = bundle / "Contents/Resources/python"
    audit = commands.output_of(
        runtime / "bin/python3",
        "-B",
        "-s",
        "-P",
        "-c",
        AUDIT_RUNTIME,
        site_packages(runtime),
        environment={**environment, "PYTHONHOME": str(runtime)},
        timeout=60,
    )
    return json.loads(audit.stdout)


def _require_satisfied(name: str, dependencies: list[str], installed: Mapping[str, str]) -> None:
    extras = KERNEL_EXTRAS if canonicalize_name(name) == KERNEL else ("",)
    for dependency in dependencies:
        requirement = Requirement(dependency)
        marker = requirement.marker
        if marker and not any(marker.evaluate({"extra": extra}) for extra in extras):
            continue
        version = installed.get(canonicalize_name(requirement.name))
        require(
            version is not None and requirement.specifier.contains(version, prereleases=True),
            f"unsatisfied bundled requirement: {name} needs {dependency}",
        )
```

10. **`scripts/release/sync_kernel/installed_app.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The app a person has installed: its quit, its replacement, its start and the way back."""

from __future__ import annotations

import http.client
import os
import re
import time
from collections.abc import Callable
from pathlib import Path

from .app_bundle import AppIdentity
from .commands import Commands
from .exceptions import UpdateError
from .utils import require

QUIT_TIMEOUT = 60
START_TIMEOUT = 45
BOOT_LINE = " app boot ==="
QUIT_APP = """
ObjC.import("AppKit");
function run(argv) {
    const apps = ObjC.unwrap($.NSWorkspace.sharedWorkspace.runningApplications);
    for (const app of apps) {
        const url = app.bundleURL;
        if (!url.isNil() && ObjC.unwrap(url.URLByResolvingSymlinksInPath.path) === argv[0]) {
            if (!app.terminate) throw new Error("the selected application refused to quit");
        }
    }
}
"""


def processes_of(commands: Commands, bundle: Path) -> list[str]:
    prefix = f"{bundle}/Contents/"
    listing = commands.output_of("ps", "-axww", "-o", "command=", timeout=5).stdout
    return [row.lstrip() for row in listing.splitlines() if row.lstrip().startswith(prefix)]


def stop_app(commands: Commands, bundle: Path) -> None:
    deadline = time.monotonic() + QUIT_TIMEOUT
    if processes_of(commands, bundle):
        commands.run("osascript", "-l", "JavaScript", "-e", QUIT_APP, bundle, timeout=10)
    while processes_of(commands, bundle):
        require(time.monotonic() < deadline, f"app process remains after {QUIT_TIMEOUT}s: {bundle}")
        time.sleep(1)


def is_healthy(port: str) -> bool:
    connection = http.client.HTTPConnection("127.0.0.1", int(port), timeout=0.5)
    try:
        connection.request("GET", "/")
        return connection.getresponse().status == 200
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


class AppLog:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._before = path.stat() if path.is_file() else None

    def text_since(self) -> str:
        if not self._path.is_file():
            return ""
        with self._path.open("rb") as stream:
            now = os.fstat(stream.fileno())
            before = self._before
            if before and (now.st_dev, now.st_ino) == (before.st_dev, before.st_ino):
                stream.seek(before.st_size)
            return stream.read().decode(errors="replace")


def port_of_last_boot(log: str, interpreter: Path) -> str | None:
    start = log.rfind(BOOT_LINE)
    if start < 0:
        return None
    boot = log[start:]
    ready = re.search(r"\[electron\] server up on http://127\.0\.0\.1:([0-9]+)\b", boot)
    if ready is None or f"[electron] spawning server: {interpreter} " not in boot:
        return None
    return ready[1]


def reopen_and_check(commands: Commands, bundle: Path, identity: AppIdentity) -> None:
    log = AppLog(Path.home() / "Library/Logs" / identity.product_name / "substrate.log")
    executable = str(bundle / "Contents/MacOS" / identity.executable_name)
    interpreter = bundle / "Contents/Resources/python/bin/python3"
    commands.run("open", "-g", bundle, timeout=10)
    deadline = time.monotonic() + START_TIMEOUT
    while time.monotonic() < deadline:
        port = port_of_last_boot(log.text_since(), interpreter)
        if port is not None and _is_running(commands, bundle, executable) and is_healthy(port):
            return
        time.sleep(0.25)
    raise UpdateError(f"reopened app did not become ready: {bundle}")


def _is_running(commands: Commands, bundle: Path, executable: str) -> bool:
    return any(
        process == executable or process.startswith(f"{executable} ")
        for process in processes_of(commands, bundle)
    )


class Replacement:
    def __init__(
        self,
        commands: Commands,
        identity: AppIdentity,
        installed: Path,
        incoming: Path,
        backup: Path,
    ) -> None:
        self._commands = commands
        self._identity = identity
        self._installed = installed
        self._incoming = incoming
        self._backup = backup
        self._incoming_folder = incoming.stat()

    def swap(self, verify: Callable[[Path], str], expected_hash: str) -> None:
        try:
            self._installed.rename(self._backup)
            self._incoming.rename(self._installed)
            require(
                verify(self._installed) == expected_hash, "installed candidate signature changed"
            )
            reopen_and_check(self._commands, self._installed, self._identity)
        except (Exception, KeyboardInterrupt) as failure:  # noqa: BLE001 — the original goes back
            self._put_back(failure)

    def _put_back(self, failure: BaseException) -> None:
        kept = f"{failure}; original kept at {self._installed}"
        try:
            self._restore()
        except (Exception, KeyboardInterrupt) as rollback:
            raise UpdateError(
                f"{failure}; rollback could not restore the original at {self._backup}: {rollback}"
            ) from rollback
        try:
            self._commands.run("open", "-g", self._installed, timeout=10)
        except (Exception, KeyboardInterrupt) as reopen:
            raise UpdateError(f"{kept}, reopen failed: {reopen}") from reopen
        raise UpdateError(f"{kept}; reopen requested") from failure

    def _restore(self) -> None:
        if not os.path.lexists(self._backup):
            return
        if os.path.lexists(self._installed):
            require(
                os.path.samestat(self._installed.stat(), self._incoming_folder),
                f"install path was recreated: {self._installed}",
            )
            stop_app(self._commands, self._installed)
            self._installed.rename(self._incoming)
        self._backup.rename(self._installed)
```

11. **`scripts/release/sync_kernel/update.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An update: the app of this commit, built with the substrate beside it, proved and installed."""

from __future__ import annotations

import fcntl
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from collections.abc import Mapping
from contextlib import ExitStack
from pathlib import Path

from .app_bundle import (
    AppIdentity,
    Signer,
    build_version,
    find_candidate,
    packaging_signer,
    properties_of,
    signed_code_hash,
)
from .commands import Commands
from .exceptions import UpdateError
from .installed_app import Replacement, processes_of, stop_app
from .kernel_runtime import KernelSource, bundled_digests, installed_wheel, stamp_runtime
from .shipping_inputs import require_clean
from .utils import head_of, read_json, require

DEFAULT_APP = "Substrate"
DEFAULT_APPLICATIONS = "/Applications"
LOGIN_PATH = '"$SUBSTRATE_SMOKE_LOGIN_PATH_VALUE"'
LOGIN_PROFILES = {
    "bash": (".bash_profile", f"export PATH={LOGIN_PATH}"),
    "zsh": (".zlogin", f"export PATH={LOGIN_PATH}"),
    "fish": (".config/fish/config.fish", f"set -gx PATH (string split -- : {LOGIN_PATH})"),
    "csh": (".login", f"setenv PATH {LOGIN_PATH}"),
    "tcsh": (".login", f"setenv PATH {LOGIN_PATH}"),
}
OTHER_PROFILE = (".profile", f"export PATH={LOGIN_PATH}")
DROPPED_PREFIXES = ("PYTHON", "XDG_", "SUBSTRATE_DAEMON_", "SUBSTRATE_TRACE_")
DROPPED_NAMES = {
    "SMOKE_UNSIGNED",
    "ELECTRON_RUN_AS_NODE",
    "SUBSTRATE_BOOT_ID",
    "BASH_ENV",
    "ENV",
    "ZDOTDIR",
}


class Update:
    def __init__(self, commands: Commands, checkout: Path, applications: Path) -> None:
        self._commands = commands
        self._checkout = checkout
        self._kernel = (checkout / "../substrate").resolve()
        self._identity = selected_identity(checkout)
        self._installed = applications / f"{self._identity.product_name}.app"
        self._head = head_of(commands, checkout)
        require_clean(commands, checkout, self._head)
        self._ui_version: str = read_json(checkout / "package.json")["version"]
        self._properties = properties_of(self._installed)
        self._build = self._build_version(self._properties)
        self._environment = {
            **os.environ,
            "SUBSTRATE_INSTALL": self._identity.install,
            "SUBSTRATE_UI_COMMIT": self._head,
        }
        self._signer: Signer = packaging_signer(commands, self._environment)
        self._code_hash = self._signed_code_hash(self._installed)
        self._folder = self._installed.stat()
        self._kernel_head = head_of(commands, self._kernel)

    def run(self) -> None:
        with (
            tempfile.TemporaryDirectory(prefix="substrate-sync-") as work,
            tempfile.TemporaryDirectory(prefix="substrate-smoke-", dir="/tmp") as smoke,
        ):
            name = self._identity.product_name
            print(f"sync-kernel: rebuilding {name} for UI {self._head}", flush=True)
            source = self._build_runtime()
            candidate = self._build_candidate(Path(work).resolve() / "builder")
            code_hash = self._verify(candidate, source)
            self._smoke_test(candidate, source, Path(smoke).resolve())
            backup = self._install(candidate, source, code_hash)
            print(f"sync-kernel: {self._installed} is ready. Prior bundle retained at {backup}.")

    def _build_runtime(self) -> KernelSource:
        self._commands.run("bash", "scripts/release/install-local-substrate.sh")
        self._commands.run("npm", "run", "build")
        self._commands.run("npm", "run", "pack:runtime")
        runtime = self._checkout / "build/python"
        return stamp_runtime(
            self._commands, self._checkout, self._kernel, runtime, self._kernel_head
        )

    def _build_candidate(self, output: Path) -> Path:
        require_clean(self._commands, self._checkout, self._head)
        self._commands.run(
            "npx",
            "--no-install",
            "electron-builder",
            "--mac",
            "--dir",
            "--config",
            "electron-builder.config.js",
            "-c.mac.notarize=false",
            "-c.forceCodeSigning=true",
            f"-c.directories.output={output}",
            "--publish",
            "never",
            environment=self._environment,
        )
        return find_candidate(output, self._identity.app_id)

    def _verify(self, bundle: Path, source: KernelSource) -> str:
        code_hash = self._signed_code_hash(bundle)
        properties = properties_of(bundle)
        require(
            self._build_version(properties) >= self._build,
            "candidate build version is older than the installed build",
        )
        runtime = bundle / "Contents/Resources/python"
        require(
            source.is_stamped_on(runtime)
            and properties.get("SubstrateKernelCommit") == source.commit
            and properties.get("SubstrateKernelVersion") == source.version
            and properties.get("SubstrateKernelReleasable") == "false",
            f"verification build provenance disagrees with the signed bundle: {bundle}",
        )
        require(
            installed_wheel(runtime, source.version) == (source.wheel, source.wheel_sha256)
            and bundled_digests(runtime, source.packages_sha256) == source.packages_sha256,
            f"wrong wheel or kernel content inside the signed bundle: {bundle}",
        )
        return code_hash

    def _smoke_test(self, candidate: Path, source: KernelSource, folder: Path) -> None:
        from .runtime_audit import audit_runtime  # noqa: PLC0415 — the install brings `packaging`

        environment = smoke_environment(folder, candidate, self._environment)
        audit_runtime(self._commands, candidate, environment, source.version)
        self._commands.run("npm", "run", "smoke:packaged", environment=environment, timeout=420)
        require(
            not processes_of(self._commands, candidate),
            f"candidate smoke left a process running: {candidate}",
        )

    def _install(self, candidate: Path, source: KernelSource, code_hash: str) -> Path:
        hold = uuid.uuid4().hex
        beside = f".{self._identity.product_name}"
        incoming = self._installed.with_name(f"{beside}.incoming-{hold}.app")
        backup = self._installed.with_name(f"{beside}.backup-{hold}.app")
        require(
            not os.path.lexists(incoming) and not os.path.lexists(backup),
            "staging or backup path already exists",
        )
        try:
            self._commands.run("ditto", candidate, incoming)
            require(
                self._verify(incoming, source) == code_hash,
                "staged candidate signature differs from verified candidate",
            )
            self._stop_installed()
            replacement = Replacement(
                self._commands, self._identity, self._installed, incoming, backup
            )
            replacement.swap(lambda bundle: self._verify(bundle, source), code_hash)
        finally:
            if incoming.is_dir():
                shutil.rmtree(incoming)
        return backup

    def _stop_installed(self) -> None:
        require_clean(self._commands, self._checkout, self._head)
        require(
            os.path.samestat(self._installed.stat(), self._folder)
            and properties_of(self._installed) == self._properties
            and self._signed_code_hash(self._installed) == self._code_hash,
            "installed bundle changed during the update",
        )
        print(f"sync-kernel: candidate verified, stopping {self._installed}", flush=True)
        stop_app(self._commands, self._installed)
        require(
            os.path.samestat(self._installed.stat(), self._folder),
            "installed bundle changed while it was stopping",
        )

    def _build_version(self, properties: Mapping[str, object]) -> tuple[int, ...]:
        return build_version(properties, self._identity, self._ui_version, self._head)

    def _signed_code_hash(self, bundle: Path) -> str:
        return signed_code_hash(self._commands, bundle, self._identity, self._signer)


def selected_identity(checkout: Path) -> AppIdentity:
    identities = read_json(checkout / "src/main/identity.json")
    name = os.environ.get("SUBSTRATE_APP") or DEFAULT_APP
    matches = [
        AppIdentity.from_record(install, record)
        for install, record in identities.items()
        if record["productName"] == name
    ]
    require(len(matches) == 1, f"no unique install record for SUBSTRATE_APP={name!r}")
    return matches[0]


def smoke_environment(
    folder: Path, candidate: Path, environment: Mapping[str, str]
) -> dict[str, str]:
    home = folder / "smoke-home"
    state = home / "state"
    state.mkdir(parents=True)
    shell = Path(environment.get("SHELL") or "/bin/zsh").name
    profile, restore = LOGIN_PROFILES.get(shell, OTHER_PROFILE)
    startup = home / profile
    startup.parent.mkdir(parents=True, exist_ok=True)
    startup.write_text(restore + "\n")
    kept = {
        name: value
        for name, value in environment.items()
        if not name.startswith(DROPPED_PREFIXES) and name not in DROPPED_NAMES
    }
    return {
        **kept,
        "HOME": str(home),
        "ZDOTDIR": str(home),
        "SUBSTRATE_HOME": str(state),
        "SMOKE_STATE": str(state),
        "SMOKE_TARGET": "packaged",
        "SHAKEOUT_APP": str(candidate),
        "SUBSTRATE_SMOKE_LOGIN_PATH_VALUE": environment.get("PATH", os.defpath),
    }


def main(checkout: Path, words: list[str], commands: Commands) -> None:
    folder = os.environ.get("SUBSTRATE_APPLICATIONS_DIR") or DEFAULT_APPLICATIONS
    try:
        applications = Path(folder).resolve(strict=True)
        with ExitStack() as locks:
            for root in sorted({checkout, applications}):
                descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
                locks.callback(os.close, descriptor)
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            require(not words, "usage: scripts/release/sync-kernel.sh")
            Update(commands, checkout, applications).run()
    except (
        UpdateError,
        OSError,
        ValueError,
        KeyError,
        subprocess.SubprocessError,
        KeyboardInterrupt,
    ) as error:
        print(f"sync-kernel: {error}", file=sys.stderr)
        sys.exit(1)
```

12. **`tests/conftest.py`**, as card 851 leaves it. Old:

```python
for _folder in ("checks", "development", "generate"):
```

New:

```python
for _folder in ("checks", "development", "generate", "release"):
```

**`scripts/checks/smallest_test_set.ts`**, which looks for a test's imports in the same folders, as card 851 leaves the list. Old:

```ts
  "scripts/development",
];
```

New:

```ts
  "scripts/development",
  "scripts/release",
];
```

13. **`tests/test_shell_scripts_name_real_modules.py`**. The audit of the bundled interpreter imports substrate in text, and has left the shell script. Old:

```python
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
```

New:

```python
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
AUDIT = SCRIPTS / "release" / "sync_kernel" / "runtime_audit.py"
```

Old, as card 851 leaves it:

```python
    for script in sorted(SCRIPTS.glob("*/*.sh")):
```

New:

```python
    for script in [*sorted(SCRIPTS.glob("*/*.sh")), AUDIT]:
```

14. **`tests/test_sync_kernel.py`**.

Below `import pytest`, new:

```python
from sync_kernel import installed_app
from sync_kernel.update import main
```

In `DisposableInstall.__init__`, as card 851 leaves the line. Old:

```python
        write(self.ui / "scripts/release/sync-kernel.sh", SCRIPT.read_text())
```

New:

```python
        write(self.ui / "scripts/release/sync-kernel.sh", SCRIPT.read_text())
        shutil.copytree(
            SCRIPT.parent / "sync_kernel",
            self.ui / "scripts/release/sync_kernel",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
```

Old:

```python
        patch.setattr(sys, "argv", ["-", str(self.ui)])
        code = SCRIPT.read_text().split("<<'PY'\n", 1)[1].rsplit("\nPY\n", 1)[0]
        module = {"__name__": "fixture"}
        exec(compile(code, str(SCRIPT), "exec"), module)
        ticks = itertools.count()
        module["time"] = SimpleNamespace(monotonic=lambda: next(ticks), sleep=lambda _: None)
        module["healthy"] = lambda port: port == "43123"
        module["run"] = self.boundary
        self.main = module["main"]
        self.quit_code = module["QUIT_APP"]
```

New:

```python
        ticks = itertools.count()
        clock = SimpleNamespace(monotonic=lambda: next(ticks), sleep=lambda _: None)
        patch.setattr(installed_app, "time", clock)
        patch.setattr(installed_app, "is_healthy", lambda port: port == "43123")
        self.run = self.output_of = self.boundary
```

In `call`. Old:

```python
            self.main()
```

New:

```python
            main(self.ui, [], self)
```

In `boundary`. Old:

```python
        environment = options.get("env")
```

New:

```python
        environment = options.get("environment")
```

Old:

```python
            assert arguments == ("-l", "JavaScript", "-e", self.quit_code, self.app)
```

New:

```python
            assert arguments == ("-l", "JavaScript", "-e", installed_app.QUIT_APP, self.app)
```

`test_shell_entry_rejects_unknown_install_with_disposable_root` does not change. Its interpreter is a link that finds no installed package, so it shows that an update starts without `packaging`. Two new tests, after it:

```python
def test_shell_entry_takes_no_argument(install):
    python = install.ui / ".venv/bin/python"
    python.parent.mkdir()
    python.symlink_to(sys.executable)
    result = subprocess.run(
        ["/bin/bash", install.ui / "scripts/release/sync-kernel.sh", "--now"],
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode == 1
    assert result.stderr == "sync-kernel: usage: scripts/release/sync-kernel.sh\n"


def test_what_the_shell_entry_starts_finds_its_input_at_its_end(install):
    python = install.ui / ".venv/bin/python"
    write(python, "#!/bin/sh\ncat\n")
    python.chmod(0o755)
    result = subprocess.run(
        ["/bin/bash", install.ui / "scripts/release/sync-kernel.sh"],
        input="typed at the terminal\n",
        text=True,
        capture_output=True,
        timeout=10,
    )
    assert (result.returncode, result.stdout) == (0, "")
```

15. The format, and the new files known to git:

```
uv run --project . ruff format scripts/release tests/test_sync_kernel.py tests/test_shell_scripts_name_real_modules.py tests/conftest.py
git add -A scripts/release
```

### Content assertions

- `sh -c 'test "$(wc -l < scripts/release/sync-kernel.sh)" -le 12'`
- `sh -c 'for module in scripts/release/sync_kernel/*.py; do test "$(wc -l < "$module")" -le 320 || { echo "$module"; exit 1; }; done'`
- `sh -c '! grep -n "<<" scripts/release/sync-kernel.sh'`
- `sh -c 'for folder in checks development generate release; do grep -q "\"scripts/$folder\"" scripts/checks/smallest_test_set.ts && grep -q "\"$folder\"" tests/conftest.py || exit 1; done'`
- The program starts from another folder, with the checkout's interpreter, and leaves no bytecode: `sh -c 'repo="$PWD"; cd / && SUBSTRATE_APPLICATIONS_DIR=/nonexistent bash "$repo/scripts/release/sync-kernel.sh" 2>"$TMPDIR/sync.err"; test $? -eq 1 && grep -q "^sync-kernel: .*/nonexistent" "$TMPDIR/sync.err"'`

### Command exit codes

- `bash -n scripts/release/sync-kernel.sh` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/release/sync-kernel.sh` returns 0
- `uv run --project . ruff check scripts/release tests/test_sync_kernel.py tests/test_shell_scripts_name_real_modules.py tests/conftest.py` returns 0
- `uv run --project . ruff format --check scripts/release tests/test_sync_kernel.py tests/test_shell_scripts_name_real_modules.py tests/conftest.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/release/sync_kernel` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/release/sync_kernel/*.py tests/test_sync_kernel.py` returns 0
- `npx tsc -p scripts` returns 0
- `npx eslint scripts/checks/smallest_test_set.ts` returns 0
- `npx prettier --check --log-level warn scripts/checks/smallest_test_set.ts` returns 0
- `npx tsx scripts/checks/smallest_test_set.ts` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_file_size.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_sync_kernel.py tests/test_shell_scripts_name_real_modules.py -q -p no:cacheprovider` returns 0

## observation contract

`test_sync_kernel.py` runs the whole update on disposable bundles, with the programs it would start replaced. It holds the order of every step, the refusals that leave the original running, the quit that takes too long, and the four failures after the swap that bring the original back. The shell entry is started three times.

No test builds or replaces an installed app. A real update is a person's act, and the close of the pass does not need one.

## rules

- 11 and 14: what ships, what a bundle says, which substrate it holds, what its interpreter holds, and the installed app are a module each, and `Update` calls named steps.
- 6 and 7: the error stands in `exceptions.py`, and what several modules call in `utils.py`.
- 15 and 16: the identity of an install, its signer and the source of a runtime are classes with their fields, where they were dicts and pairs.
- 18 and 21: the programs an update runs are handed to it, so the test gives its own and no longer takes the code out of the text of a script.

## done criteria

No source file of the scripts is over 500 lines, and an update refuses, proves and replaces what it did.

## notes

The plan names the file to cut, and the form its folder. The names of the modules inside are the gap this card fills.

`packaging` was imported inside a function. `runtime_audit.py` imports it at its top, and `update.py` imports that module in the step that runs it, after the install script has brought `packaging` into the `.venv`. That is the one import that does not stand at the top of its module, and its line says why.

The old script came to Python on standard input, so what Python started found that input at its end. `</dev/null` gives them the same.

The message for an argument is asked for after the locks, as before.

`python -I` hides the folder of a script that is run, but not a folder that is run. The writer tried it on three typed files. The reviewer ran the test of the update against the modules as they were first written. `E402` allows a change of `sys.path` between imports, so `__main__.py` needs no mark.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file cut, with its test: one concept.

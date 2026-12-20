---
id: 068
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 068 — an image is measured, scaled and stored in one place each

## scope

In `src/substrate_tools/image_tools.py` `sips` is asked for an image's size in one function, and the command line of Chrome is written in one. Scaling, capturing and storing are functions of their own, and every file they make is in a temporary folder that a `with` removes.

## prerequisites

- 062 (types the helper it calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/image_tools.py`
- `src/substrate/record/blobstore.py`
- `tests/fixtures/tool_args/read_family.json`, "read_image_cases" and "fetch_url_image_cases"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An image is scaled only when a side is longer than 1,568 pixels, and its longest side is then 1,568.
- The answer keeps its four keys, in their order.
- Chrome is started with `--headless`, and once more with `--headless=new` when that fails.
- Every refusal keeps its type and text, also `int`'s own for a size `sips` gives as `<nil>`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/image_tools.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Lines 7–17. Old:

```python
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.record.blobstore import BlobStore
from substrate_tools.tool import ToolContext
from substrate_tools.utils import resolve_path
```

New:

```python
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.record.blobstore import BlobStore
from substrate_tools.tool import ToolContext
from substrate_tools.utils import resolve_path

_LONGEST_SIDE_PIXELS = 1568
_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
_CHROME_SECONDS = 60
```

Lines 28–126, from `def read_image` to the end. New:

```python
def read_image(root: Path, args: ReadImage, ctx: ToolContext | None = None) -> dict[str, Any]:
    path = resolve_path(root, args.path)
    size = _image_size(path, asked_for=path)
    if max(size) <= _LONGEST_SIDE_PIXELS:
        return _stored(path.read_bytes(), size, ctx)
    with tempfile.TemporaryDirectory() as folder:
        scaled = Path(folder) / "scaled.png"
        _scale(path, scaled)
        return _stored(scaled.read_bytes(), _image_size(scaled, asked_for=path), ctx)


def _image_size(image: Path, *, asked_for: Path) -> tuple[int, int]:
    probe = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(image)],
        capture_output=True,
        text=True,
        check=False,
    )
    pixels: dict[str, int] = {}
    for line in probe.stdout.splitlines():
        key, _, value = line.partition(":")
        if key.strip() in ("pixelWidth", "pixelHeight"):
            pixels[key.strip()] = int(value.strip())
    if probe.returncode != 0 or len(pixels) < 2:
        raise ValueError(f"read_image: {asked_for} is not an image (sips could not read it)")
    return pixels["pixelWidth"], pixels["pixelHeight"]


def _scale(image: Path, scaled: Path) -> None:
    subprocess.run(
        ["sips", "-Z", str(_LONGEST_SIDE_PIXELS), str(image), "--out", str(scaled)],
        check=True,
        capture_output=True,
    )


def _stored(image: bytes, size: tuple[int, int], context: ToolContext | None) -> dict[str, Any]:
    if context is None or context.record_root is None:
        raise RuntimeError("read_image: no active run record (the tool runs outside a run)")
    blob = BlobStore(Path(context.record_root)).put(image)
    width, height = size
    return {"$blob": blob.sha256, "bytes": blob.bytes, "width": width, "height": height}


def fetch_url_image(
    root: Path, args: FetchUrlImage, ctx: ToolContext | None = None
) -> dict[str, Any]:
    url = str(args.url)
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"fetch_url_image takes an http(s) URL, not {url!r}")
    if not Path(_CHROME).exists():
        raise RuntimeError(
            "fetch_url_image: Google Chrome not found at /Applications/Google Chrome.app"
        )
    with tempfile.TemporaryDirectory() as folder:
        screenshot = Path(folder) / "page.png"
        _capture(url, screenshot)
        return read_image(root, ReadImage(str(screenshot)), ctx)


def _capture(url: str, screenshot: Path) -> None:
    first = subprocess.run(
        _chrome_command("--headless", url, screenshot),
        check=False,
        capture_output=True,
        timeout=_CHROME_SECONDS,
    )
    if first.returncode != 0:
        subprocess.run(
            _chrome_command("--headless=new", url, screenshot),
            check=True,
            capture_output=True,
            timeout=_CHROME_SECONDS,
        )


def _chrome_command(headless: str, url: str, screenshot: Path) -> list[str]:
    return [
        _CHROME,
        headless,
        "--disable-gpu",
        f"--screenshot={screenshot}",
        "--window-size=1440,900",
        url,
    ]
```

### Content assertions

- `sh -c 'test "$(grep -c "\"pixelWidth\", \"-g\"" src/substrate_tools/image_tools.py)" -eq 1'`
- `sh -c '! grep -nE "mkstemp|unlink" src/substrate_tools/image_tools.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/image_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,SIM115 src/substrate_tools/image_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/image_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_read_tool_arguments.py tests/topologies/tool_loop/test_tool_output_caps.py tests/test_structure.py` returns 0

## observation contract

On a Mac the tests run the real `sips` on a small image, on one 1,700 pixels wide and on a text file, and store the bytes in a record. A stand-in writes the file Chrome would.

## rules

- 12: the size was read twice and Chrome's command written twice.
- 14: `read_image` says: measure, scale if too large, store.
- 19: a `with` removes the temporary files; a `finally` did.

## done criteria

Each outside program is named in one place.

## notes

The screenshot is a file that does not exist until Chrome writes it; before, it was made empty first. When Chrome writes nothing, `sips` gives no size in either case, and the refusal is the same.

A probe in the writer's scratch folder showed that `sips -Z 1568 … --out` writes to a path that does not exist yet: 1,700 by 40 became 1,568 by 37.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.

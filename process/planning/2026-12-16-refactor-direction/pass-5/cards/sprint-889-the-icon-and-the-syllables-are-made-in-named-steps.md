---
id: 889
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 889 — the icon and the syllables are made in named steps

*Committed in substrate-ui.*

## scope

`make_icon.py` and `build_syllables_cmudict.py` read their arguments, make their content and write it in separate functions, and their descriptions tell no history. The icon, the table, the lines they print and their exit codes stay.

## prerequisites

- 851

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/generate/make_icon.py`
- `scripts/generate/build_syllables_cmudict.py`, as card 851 leaves it
- `topologies/session/language_analysis/text_measurement/measures.py`, which reads the table

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `build/icon.icns` and `build/icon-1024.png` come out with the same pixels, at the same places.
- The table has the same bytes: no time is written into its gzip head.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/make_icon.py`
- `scripts/generate/build_syllables_cmudict.py`

### Edits

1. **`scripts/generate/make_icon.py`**, its docstring, whole. New:

```python
"""Build build/icon.icns, the app's icon, from the mascot's picture.

The source is a 1024 x 1024 PNG, MASCOT-canonical-oref.png in substrate-art. macOS does not round an
app's icon, so the picture is placed on Apple's icon grid: an 824 x 824 rounded rectangle (corner
radius about 185) in the middle of a transparent 1024 canvas. `iconutil` then packs the ten standard
sizes into an .icns.

It needs Pillow (`python3 -m pip install pillow`) and macOS's `iconutil`. The icon is committed, so
a release needs neither.

  python3 scripts/generate/make_icon.py <mascot.png>
"""
```

From the line of `CANVAS` to the end of the file. New:

```python
PREVIEW = REPO / "build" / "icon-1024.png"
CANVAS, ART, RADIUS = 1024, 824, 185
ICON_SIZES = (16, 32, 128, 256, 512)


def on_the_icon_grid(picture: Image.Image) -> Image.Image:
    art = picture.convert("RGBA").resize((ART, ART), Image.LANCZOS)
    mask = Image.new("L", (ART, ART), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, ART - 1, ART - 1), radius=RADIUS, fill=255)
    art.putalpha(mask)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    margin = (CANVAS - ART) // 2
    canvas.paste(art, (margin, margin), art)
    return canvas


def save_sizes(icon: Image.Image, iconset: Path) -> None:
    for size in ICON_SIZES:
        icon.resize((size, size), Image.LANCZOS).save(iconset / f"icon_{size}x{size}.png")
        double = icon.resize((size * 2, size * 2), Image.LANCZOS)
        double.save(iconset / f"icon_{size}x{size}@2x.png")


def pack(icon: Image.Image) -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        iconset = Path(folder) / "icon.iconset"
        iconset.mkdir()
        save_sizes(icon, iconset)
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT)], check=True)


def source_named_by(arguments: list[str]) -> Path:
    source = Path(arguments[0]).resolve()
    if not source.is_file():
        raise SystemExit(f"make_icon: {source} is not a file\n{USAGE}")
    if shutil.which("iconutil") is None:
        raise SystemExit("make_icon: iconutil not found (macOS only)")
    return source


def main(arguments: list[str]) -> int:
    if not arguments:
        print(USAGE, file=sys.stderr)
        return 1
    source = source_named_by(arguments)
    with Image.open(source) as picture:
        icon = on_the_icon_grid(picture)
    pack(icon)
    icon.save(PREVIEW)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes) from {source.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```

2. **`scripts/generate/build_syllables_cmudict.py`**, the whole file below its two license lines. New:

```python
"""Write the table of syllables that the readability measures read.

The words come from the Carnegie Mellon University Pronouncing Dictionary, through the `cmudict`
package. A word's syllables are the vowels of its first pronunciation, the phones that carry a
stress digit, which is the count textstat uses. A word the table lacks falls back to the rule of
vowel groups in the session's text measures.

Usage: build_syllables_cmudict.py <out_file.tsv.gz>
"""

from __future__ import annotations

import gzip
import importlib.metadata
import sys
from pathlib import Path

import cmudict


def syllables(pronunciation: list[str]) -> int:
    return sum(1 for phone in pronunciation if phone[-1].isdigit())


def syllable_rows(pronunciations: dict[str, list[list[str]]]) -> list[tuple[str, int]]:
    return sorted((word, syllables(known[0])) for word, known in pronunciations.items() if known)


def table_text(rows: list[tuple[str, int]], version: str) -> str:
    head = [
        f"# CMU Pronouncing Dictionary via the cmudict package {version}; syllables = stressed",
        "# vowels of the first pronunciation. Built by scripts/generate/build_syllables_cmudict.py.",
    ]
    return "\n".join([*head, *(f"{word}\t{count}" for word, count in rows)]) + "\n"


def write_compressed(path: Path, text: str) -> None:
    with path.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as packed:
        packed.write(text.encode("utf-8"))


def main(arguments: list[str]) -> int:
    version = importlib.metadata.version("cmudict")
    rows = syllable_rows(cmudict.dict())
    write_compressed(Path(arguments[1]), table_text(rows, version))
    print(f"syllables: {len(rows)} words, cmudict {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```

3. The format:

```
uv run --project . ruff format scripts/generate/make_icon.py scripts/generate/build_syllables_cmudict.py
```

### Content assertions

- `sh -c '! grep -nEi "sprint|review 20|shipped Electron" scripts/generate/make_icon.py scripts/generate/build_syllables_cmudict.py'`
- The old script and the new one write the same table, at one path, and print the same line:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/generate/build_syllables_cmudict.py > "$kept/before.py"
uv run --project . python "$kept/before.py" "$kept/table.gz" > "$kept/old"; mv "$kept/table.gz" "$kept/old.gz"
uv run --project . python scripts/generate/build_syllables_cmudict.py "$kept/table.gz" > "$kept/new"
cmp "$kept/old" "$kept/new"; cmp "$kept/old.gz" "$kept/table.gz"
'
```

- The old script and the new one make the same icon from one drawn picture, and refuse alike. The committed icon is put back:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/generate/make_icon.py > scripts/generate/before.py
trap "rm -f scripts/generate/before.py; git checkout HEAD -- build/icon.icns build/icon-1024.png" EXIT
uv run --project . python -c "
import sys
from PIL import Image
Image.linear_gradient(\"L\").resize((1024, 1024)).convert(\"RGB\").save(sys.argv[1])" "$kept/mascot.png"
for name in before make_icon; do
  uv run --project . python "scripts/generate/$name.py" "$kept/mascot.png" > "$kept/$name.out"
  cp build/icon-1024.png "$kept/$name.png"; cp build/icon.icns "$kept/$name.icns"
  (set +e; uv run --project . python "scripts/generate/$name.py"; echo "exit $?"; uv run --project . python "scripts/generate/$name.py" /nonexistent.png; echo "exit $?") > "$kept/$name.refused" 2>&1
done
for kind in out png icns refused; do cmp "$kept/before.$kind" "$kept/make_icon.$kind"; done
'
```

### Command exit codes

- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/make_icon.py scripts/generate/build_syllables_cmudict.py` returns 0
- `git diff --exit-code -- build` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; the card changes no behavior. Both scripts run whole in the assertions.

## rules

- 8: the descriptions say what is made and how to make it. The docstring named `substrate.language.measures`, a module gone since the measures came to the app.
- 14 and 18: the picture, the rows and the text are made by functions that take values; the last steps write.
- 19: the picture is closed by a `with`.

## done criteria

Both comparisons pass, and no file of `build/` changes.

## notes

The second script has always taken its argument from the whole of `sys.argv` and ends with Python's own error when it has none; it still does.

Card 851 changed the path the table's head names. The committed table keeps the old one and is not written again here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

---
id: 462
status: pending
phase: 5
pass_kind: finish
---

# Sprint 462 — each kind of attachment has its reader

*Committed in substrate-ui.*

## scope

`session_inputs/attachments.py` checks each attachment once, where it enters, and turns it into a `SentAttachment`. A table names the function that gives the text of each kind. The two functions of complexity 14 leave the baseline.

## prerequisites

- 430 (moves `WorkspaceEscapeError` out of `workspace_access/folder.py`)
- 448 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_inputs/attachments.py`
- `topologies/session/events.py`, `Attachment`
- `topologies/session/workspace_access/folder.py`, `workspace_target`
- `daemon/sessions/routes_turn.py`, the call of `resolve_attachments`
- `tests/test_turn_attachments_388.py`, `test_turn_attachments_446.py`, `test_turn_attachments_453.py`
- `tests/test_attachment_images_460.py`, `test_attachment_marks_452.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every text a model reads and every text of a refusal stays, byte for byte.
- The attachments are checked and read one after the other, so the first bad one is the one named, and each takes its share of the room before the next is read.
- `decode_any`, `resolve_attachments`, `ATTACHMENT_KINDS` and the constants `ATTACH_*` keep their names and values.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_inputs/attachments.py`
- `scripts/complexity_baseline.json`, two entries go

### Edits

1. **`topologies/session/session_inputs/attachments.py`**, the whole file below its two license lines. New:

```python
"""An Input's attachments as the text a model reads or a reference line, and decoding any text."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path

from msgspec import Struct

from topologies.session.session_records.damage import damage_words
from topologies.session.events import Attachment
from topologies.session.workspace_access.folder import workspace_target
from substrate import CRCMismatchError, RecordGapError, read_record


class AttachmentKind(StrEnum):
    FILE = "file"
    FOLDER = "folder"
    LINES = "lines"
    IMAGE = "image"
    TIME_RANGE = "time_range"
    ELEMENT = "element"
    PLAN_ITEM = "plan_item"
    EVENT = "event"


ATTACHMENT_KINDS = tuple(kind.value for kind in AttachmentKind)
KINDS_WITH_A_GIVEN_TEXT = (AttachmentKind.LINES, AttachmentKind.FOLDER)

ATTACH_FILE_INLINE_MAX = 64 * 1024
ATTACH_MESSAGE_INLINE_MAX = 256 * 1024
ATTACH_READ_MAX = 2 * 1024 * 1024
ATTACH_FOLLOW = "read it with your file tools"
ATTACH_NOT_INLINED = "(not inlined: "
ATTACH_NOT_FOUND = "(not found when the message was sent: "
ATTACH_BINARY_SNIFF = 8 * 1024

_COUNTED_AT_ONCE = 1 << 20
_UTF8_MARK = b"\xef\xbb\xbf"
_UTF16_MARKS = (b"\xff\xfe", b"\xfe\xff")

type TextAndRoom = tuple[str, int | None]


class SentAttachment(Struct, frozen=True):
    kind: AttachmentKind
    label: str
    ref: str
    span: tuple[float, ...]
    given: str | None

    @property
    def place(self) -> str:
        if self.kind is AttachmentKind.LINES:
            return f"{self.ref}, {_span_note(self.span)}"
        return self.ref

    @property
    def follow(self) -> str:
        if self.kind is AttachmentKind.LINES:
            return "read them with your file tools"
        return ATTACH_FOLLOW


def decode_any(data: bytes) -> tuple[str, str] | None:
    if data.startswith(_UTF8_MARK):
        return data[3:].decode("utf-8", errors="replace"), "UTF-8"
    if data.startswith(_UTF16_MARKS):
        try:
            return data.decode("utf-16"), "UTF-16"
        except UnicodeDecodeError:
            pass
    if b"\x00" in data[:ATTACH_BINARY_SNIFF]:
        return None
    try:
        return data.decode("utf-8"), "UTF-8"
    except UnicodeDecodeError:
        return data.decode("latin-1"), "Latin-1"


def _image_format(head: bytes) -> str | None:
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if head.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if head.startswith((b"GIF87a", b"GIF89a")):
        return "GIF"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "WebP"
    return None


def _is_binary(head: bytes) -> bool:
    return not head.startswith((_UTF8_MARK, *_UTF16_MARKS)) and b"\x00" in head


def _human_size(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / (1024 * 1024):.1f} MB"


def _line_count(text: str) -> int:
    return text.count("\n") + (1 if text and not text.endswith("\n") else 0)


def _span_note(span: tuple[float, ...]) -> str:
    if len(span) == 4:
        return f"{int(span[0])}:{int(span[1])}–{int(span[2])}:{int(span[3])}"
    if int(span[0]) == int(span[1]):
        return f"line {int(span[0])}"
    return f"lines {int(span[0])}–{int(span[1])}"


def _slice_span(text: str, span: tuple[float, ...]) -> str:
    lines = text.splitlines(keepends=True)
    if len(span) == 2:
        return "".join(lines[int(span[0]) - 1 : int(span[1])])
    l1, c1, l2, c2 = (int(x) for x in span)
    part = lines[l1 - 1 : l2]
    if not part:
        return ""
    if len(part) == 1:
        return part[0][c1 - 1 : c2]
    return part[0][c1 - 1 :] + "".join(part[1:-1]) + part[-1][:c2]


def _not_found(place: str) -> TextAndRoom:
    return f"{ATTACH_NOT_FOUND}{place})", None


def _by_reference(why: str, place: str, follow: str) -> TextAndRoom:
    return f"{ATTACH_NOT_INLINED}{why}; {place}; {follow})", None


def _image_by_reference(sent: SentAttachment, target: Path, head: bytes) -> TextAndRoom:
    found = _image_format(head)
    image = f"an image, {found}" if found else "an image"
    size = _human_size(target.stat().st_size)
    return _by_reference(f"{image}, {size}", sent.ref, ATTACH_FOLLOW)


def _head_of(target: Path) -> bytes:
    with target.open("rb") as file:
        return file.read(ATTACH_BINARY_SNIFF)


def _lines_on_disk(target: Path) -> int:
    with target.open("rb") as file:
        return sum(chunk.count(b"\n") for chunk in iter(lambda: file.read(_COUNTED_AT_ONCE), b""))


def _if_it_fits(sent: SentAttachment, text: str, room: int, what: str, opening: str) -> TextAndRoom:
    used = len(text.encode("utf-8"))
    measured = f"{_human_size(used)}, {_line_count(text):,} lines"
    if used > ATTACH_FILE_INLINE_MAX:
        why = f"{measured}, over the 64 KB {what} goes inline"
        return _by_reference(why, sent.place, sent.follow)
    if used > room:
        why = f"{measured}, past the 256 KB a message inlines"
        return _by_reference(why, sent.place, sent.follow)
    return f"({opening})\n{text}", used


def _text_on_disk(sent: SentAttachment, target: Path, head: bytes, room: int) -> TextAndRoom:
    size = target.stat().st_size
    binary = _by_reference(f"{_human_size(size)}, binary", sent.ref, ATTACH_FOLLOW)
    if _is_binary(head):
        return binary
    if size > ATTACH_READ_MAX:
        lines = "" if head.startswith(_UTF16_MARKS) else f", {_lines_on_disk(target):,} lines"
        why = f"{_human_size(size)}{lines}, over the 64 KB a file goes inline"
        return _by_reference(why, sent.place, sent.follow)
    decoded = decode_any(target.read_bytes())
    if decoded is None:
        return binary
    text, encoding = decoded
    if sent.kind is AttachmentKind.LINES:
        text = _slice_span(text, sent.span)
    opening = sent.place if encoding == "UTF-8" else f"{sent.place}, {encoding}"
    return _if_it_fits(sent, text, room, "a file", opening)


def _file_text(sent: SentAttachment, workspace: Path, room: int) -> TextAndRoom:
    target = workspace_target(workspace, sent.ref or ".")
    if not target.is_file():
        return _not_found(sent.place)
    head = _head_of(target)
    if _image_format(head) is not None:
        return _image_by_reference(sent, target, head)
    return _text_on_disk(sent, target, head, room)


def _image_text(sent: SentAttachment, workspace: Path, _room: int) -> TextAndRoom:
    target = workspace_target(workspace, sent.ref or ".")
    if not target.is_file():
        return _not_found(sent.place)
    return _image_by_reference(sent, target, _head_of(target))


def _lines_text(sent: SentAttachment, workspace: Path, room: int) -> TextAndRoom:
    target = workspace_target(workspace, sent.ref or ".")
    if sent.given is not None:
        return _if_it_fits(sent, sent.given, room, "a selection", sent.place)
    if not target.is_file():
        return _not_found(sent.place)
    return _text_on_disk(sent, target, _head_of(target), room)


def _folder_text(sent: SentAttachment, workspace: Path, room: int) -> TextAndRoom:
    target = workspace_target(workspace, sent.ref or ".")
    if not target.is_dir():
        return _not_found(f"{sent.ref}/")
    base = workspace.resolve(strict=True)
    shown = f"{target.relative_to(base) if target != base else '.'}/"
    follow = "list it with your file tools"
    if sent.given is None:
        return _by_reference("no listing was sent", shown, follow)
    size = len(sent.given.encode("utf-8"))
    if size > room:
        why = "a folder listing, past the 256 KB a message inlines"
        return _by_reference(why, shown, follow)
    return sent.given, size


def _no_text(_sent: SentAttachment, _workspace: Path, _room: int) -> TextAndRoom:
    return "", 0


WORKSPACE_TEXTS: dict[AttachmentKind, Callable[[SentAttachment, Path, int], TextAndRoom]] = {
    AttachmentKind.FILE: _file_text,
    AttachmentKind.FOLDER: _folder_text,
    AttachmentKind.LINES: _lines_text,
    AttachmentKind.IMAGE: _image_text,
    AttachmentKind.TIME_RANGE: _no_text,
    AttachmentKind.ELEMENT: _no_text,
    AttachmentKind.PLAN_ITEM: _no_text,
}


def _workspace_text(sent: SentAttachment, workspace: Path, room: int) -> TextAndRoom:
    try:
        return WORKSPACE_TEXTS[sent.kind](sent, workspace, room)
    except OSError as exc:
        why = f"it could not be read, {exc.strerror or type(exc).__name__}"
        return _by_reference(why, sent.ref, ATTACH_FOLLOW)


def _event_text(record_root: Path, reference: str, index: int) -> str:
    found = re.fullmatch(r"seq:(\d+)", reference)
    if found is None:
        raise ValueError(f"attachments[{index}].ref must be seq:<n> for an event")
    seq = int(found.group(1))
    try:
        entry = next((e for e in read_record(record_root) if e.get("seq") == seq), None)
    except (RecordGapError, CRCMismatchError) as exc:
        raise ValueError(damage_words(exc)) from exc
    if entry is None:
        raise ValueError(f"the record has no event at seq {seq}")
    return json.dumps(
        {"kind": entry.get("kind"), "payload": entry.get("payload")}, ensure_ascii=False
    )


def _is_line_range(span: tuple[float, ...]) -> bool:
    if any(x != int(x) for x in span):
        return False
    if len(span) == 2:
        return 1 <= span[0] <= span[1]
    if len(span) != 4:
        return False
    first_line, first_column, last_line, last_column = span
    return (
        1 <= first_line <= last_line
        and first_column >= 1
        and last_column >= 0
        and (first_line < last_line or first_column <= last_column + 1)
    )


def _sent_span(raw: object, kind: AttachmentKind, index: int) -> tuple[float, ...]:
    if not (
        isinstance(raw, list)
        and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in raw)
    ):
        raise ValueError(f"attachments[{index}].span must be a list of numbers")
    span = tuple(float(x) for x in raw)
    if kind is AttachmentKind.LINES and not _is_line_range(span):
        raise ValueError(
            f"attachments[{index}].span must be [first, last] lines or "
            "[line, column, line, column], from 1"
        )
    return span


def _sent_text(raw: object, kind: AttachmentKind, index: int) -> str | None:
    if raw is None:
        return None
    if kind not in KINDS_WITH_A_GIVEN_TEXT or not isinstance(raw, str):
        raise ValueError(
            f"attachments[{index}].text is a folder's listing or a line range's text, a string"
        )
    return raw


def _sent_attachment(item: object, index: int) -> SentAttachment:
    if not isinstance(item, dict):
        raise ValueError(f"attachments[{index}] must be an object")
    if item.get("kind") not in ATTACHMENT_KINDS:
        raise ValueError(f"attachments[{index}].kind must be one of {', '.join(ATTACHMENT_KINDS)}")
    kind, label, ref = AttachmentKind(item["kind"]), item.get("label"), item.get("ref")
    if not isinstance(label, str) or not label:
        raise ValueError(f"attachments[{index}].label must be a non-empty string")
    if not isinstance(ref, str):
        raise ValueError(f"attachments[{index}].ref must be a string")
    span = _sent_span(item.get("span", []), kind, index)
    return SentAttachment(kind, label, ref, span, _sent_text(item.get("text"), kind, index))


def resolve_attachments(
    raw: object, workspace: Path, record_root: Path
) -> tuple[tuple[Attachment, ...], int]:
    if raw is None:
        return (), 0
    if not isinstance(raw, list):
        raise ValueError("attachments must be a list or absent")
    out: list[Attachment] = []
    room = ATTACH_MESSAGE_INLINE_MAX
    by_reference = 0
    for index, item in enumerate(raw):
        sent = _sent_attachment(item, index)
        if sent.kind is AttachmentKind.EVENT:
            text, used = _event_text(record_root, sent.ref, index), 0
        else:
            text, used = _workspace_text(sent, workspace, room)
        if used is None:
            by_reference += 1
        else:
            room -= used
        out.append(Attachment(sent.kind.value, sent.label, sent.ref, sent.span, text))
    return tuple(out), by_reference
```

2. **`scripts/complexity_baseline.json`**, the two entries go:

```json
    {
      "path": "topologies/session/session_inputs/attachments.py",
      "function": "_attachment_text",
      "complexity": 14
    },
    {
      "path": "topologies/session/session_inputs/attachments.py",
      "function": "resolve_attachments",
      "complexity": 14
    },
```

### Content assertions

- `sh -c '! grep -n "session_inputs/attachments" scripts/complexity_baseline.json'`
- The kinds keep their words and their order, and each but `event` has a reader:

```
uv run --project . python -c '
from topologies.session.session_inputs.attachments import ATTACHMENT_KINDS, WORKSPACE_TEXTS
assert ATTACHMENT_KINDS == ("file", "folder", "lines", "image", "time_range", "element", "plan_item", "event")
assert {*WORKSPACE_TEXTS, "event"} == set(ATTACHMENT_KINDS)
'
```

### Command exit codes

- `uv run --project . ruff check topologies/session/session_inputs` returns 0
- `uv run --project . ruff format --check topologies/session/session_inputs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400,F401 topologies/session/session_inputs/attachments.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_inputs/attachments.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/test_turn_attachments_388.py tests/test_turn_attachments_446.py tests/test_turn_attachments_453.py tests/test_attachment_images_460.py tests/test_attachment_marks_452.py tests/test_file_lines_469.py tests/test_file_encodings_462.py tests/orchestration/session/test_attachments.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The three files `test_turn_attachments_*.py` and `test_attachment_images_460.py` send attachments through `POST /api/session/<id>/turn`. They compare the whole text of each kind on the record, inline and by reference, the words of each refusal, and the count `by_reference` of `TURN_ACCEPTED`.

## rules

- 13: interchangeable behaviors chosen by a kind are a table of functions.
- 14: checking an attachment, reading it and sharing out the room are three jobs.
- 16: the kinds are an `Enum`; an attachment from outside is checked once and has a type after that.

## done criteria

A new kind is one member of the enum and one line of the table.

## notes

A text's room is the bytes it takes inline, and `None` when only a reference goes: so a reference cannot also take room, which the three values of today allowed.

`SentAttachment` is not the recorded `Attachment`, because the page may send no text or an empty one, and a folder answers the two differently.

`daemon/text_forms.py` and the file routes import `ATTACH_BINARY_SNIFF` and `decode_any`, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its baseline, one concept.

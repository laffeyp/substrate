---
id: 013
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 013 — `record` package face drops `UnsupportedFrameVersion` alias

## scope

`record/__init__.py` exports only `UnsupportedFrameVersionError`.

## prerequisites

- 002, 011

## artifact contract

### Files modified

- `src/substrate/record/__init__.py`

### Edits

Remove `UnsupportedFrameVersion` from import and `__all__`; keep `UnsupportedFrameVersionError`.

### Content assertions

- `sh -c '! git grep -n UnsupportedFrameVersion[^E] -- src/substrate/record/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_unsupported_frame_version.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## self-review checklist

- [x] One file.
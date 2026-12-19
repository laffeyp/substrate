---
id: 005
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 005 — the app's lock file records substrate's new extra

## scope

`../substrate-ui/uv.lock` is written again by `uv lock`, because it records the requirements and extras of the substrate beside it. No package of the app changes its version. This card is committed in substrate-ui.

## prerequisites

- 004 (adds the extra `examples` to substrate's `pyproject.toml`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The app installs `substrate-kernel[openai-compat]` and no Jinja2.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/uv.lock`, written by `uv lock`

### Edits

**`../substrate-ui/uv.lock`**: run `uv lock --project ../substrate-ui` from the root of substrate. In the entry of `substrate-kernel` it adds the two requirements on `jinja2`, one for `dev` and one for `examples`, and the extra `examples` to `provides-extras`. No line of the lock is typed by hand.

### Content assertions

- `grep -q '^provides-extras = \["dev", "examples", "openai-compat", "swebench"\]' ../substrate-ui/uv.lock`
- `sh -c '! grep -q "^name = \"jinja2\"" ../substrate-ui/uv.lock'`
- `sh -c '! git -C ../substrate-ui diff HEAD -- uv.lock | grep -E "^-version"'`

### Command exit codes

- `uv lock --project ../substrate-ui` returns 0
- `uv lock --check --project ../substrate-ui` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the lock is worked out from the two `pyproject.toml` files and is written by the tool that reads them.

## done criteria

`uv lock --check` passes in substrate-ui against the substrate beside it.

## notes

The commit is made in `../substrate-ui`, on its branch `pass4`, with that repository's hook: `git -C ../substrate-ui -c core.hooksPath=.githooks commit`. The two repositories share no commit.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.

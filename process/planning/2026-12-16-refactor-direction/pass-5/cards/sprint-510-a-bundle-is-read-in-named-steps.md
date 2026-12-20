---
id: 510
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 510 — a bundle is read in named steps

*Committed in substrate-ui.*

## scope

In `guidance_bundles/bundles.py` finding a bundle's folder, reading a list of names from its `bundle.toml` and finding the names a folder of bundles holds are one function each. `load_bundle` and `list_bundles` leave the complexity baseline. In `template.py` the pattern of a condition is replaced by the regular-expression module itself. The docstrings of both tell no history.

## prerequisites

- 427 (leaves both modules without their errors)
- 447, 448, 501 (change `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `template.py`, as card 427 leaves them
- `tests/orchestration/bundles/test_bundles.py`, `test_shipped_bundles.py`, `test_template_interpolation.py`, `test_wizard_templates.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A user's bundle comes before a shipped one, the session's before an application's, and a bundle that cannot be read is left out of the list, as today.
- Each refusal keeps its class and its text.
- `_SHIPPED_SESSION_BUNDLES`, `_default_bundles_root` and `files` stay names of the module: a test replaces them.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`
- `topologies/session/prompt_assembly/guidance_bundles/template.py`
- `scripts/complexity_baseline.json`, two entries go

### Edits

1. **`topologies/session/prompt_assembly/guidance_bundles/bundles.py`**, its docstring, lines 3–16. Old:

```python
"""Bundle loader + extends chain + seed assembler — piece H.

The tech spec lays the on-disk shape at `~/.substrate/bundles/<name>/`:
five prose slot files (or slot folders), a `corpus/` directory, and a
`bundle.toml` metadata + composition block. This module loads a bundle,
resolves its `extends` chain via C3 linearisation, and assembles the
seed string a session opens with.

Sprint 229 ships the loader + extends + assembler. Sprint 230 ships
slot declaration + binding + fallback (a separate concept — the
per-topology manifest's `[slots]` block picks values from the bundle
loaded here). Sprint 231 ships the five default bundles. Sprint 232
ships the Mad Lib wizard on top of the shape here declares.
"""
```

New:

```python
"""Guidance bundles: the prose a session is guided by, and the bundles each one extends.

A bundle is a folder with a `bundle.toml` and its prose, `methodology`, `style` and `per_turn`, each
a file `<slot>.md` or a folder of them. A user's bundles are in `~/.substrate/bundles/<name>/`; the
shipped ones are beside this module and with the applications.
"""
```

Lines 20–22. Old:

```python
import tomllib
from collections.abc import Iterator
from importlib.resources import files
```

New:

```python
import tomllib
from collections.abc import Iterator
from contextlib import suppress
from importlib.resources import files
```

Line 26. Old:

```python
from msgspec import Struct

```

New:

```python
from msgspec import Struct

from substrate import substrate_home
```

Lines 68–73. Old:

```python
def _default_bundles_root() -> Path:
    from substrate import substrate_home

    substrate_home = substrate_home

    return substrate_home() / "bundles"
```

New:

```python
def _default_bundles_root() -> Path:
    return substrate_home() / "bundles"
```

Lines 132–203, `load_bundle`. New:

```python
def _known_name(name: str, root: Path) -> str:
    return name if (root / name).is_dir() else LEGACY_BUNDLE_NAMES.get(name, name)


def _bundle_dir(name: str, root: Path, *, shipped_fallback: bool) -> Path:
    own = root / name
    if own.is_dir():
        return own
    shipped = _shipped_bundle_dir(name) if shipped_fallback else None
    if shipped is None:
        raise BundleNotFoundError(f"no bundle at {own}")
    return shipped


def _table(raw: dict[str, Any], name: str) -> dict[str, Any]:
    table = raw.get(name)
    return table if isinstance(table, dict) else {}


def _names(value: object, wanted: str, bundle_dir: Path) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)):
        raise BundleError(f"bundle at {bundle_dir}: {wanted}; got {type(value).__name__}")
    return tuple(str(name) for name in value)


def load_bundle(
    name: str, *, bundles_root: Path | None = None, shipped_fallback: bool | None = None
) -> Bundle:
    check_path_component("bundle", name)
    if shipped_fallback is None:
        shipped_fallback = bundles_root is None
    root = _bundles_root(bundles_root)
    name = _known_name(name, root)
    bundle_dir = _bundle_dir(name, root, shipped_fallback=shipped_fallback)
    toml_path = bundle_dir / "bundle.toml"
    if not toml_path.is_file():
        raise BundleError(f"bundle at {bundle_dir}: missing bundle.toml")
    raw = tomllib.loads(toml_path.read_text(encoding="utf-8"))
    metadata = {**raw, **{key: value for key, value in _table(raw, "bundle").items() if value}}
    enabled = _table(raw, "tools").get("enabled")
    retrieval = raw.get("retrieval") or {}
    return Bundle(
        name=str(metadata.get("name") or name),
        description=str(metadata.get("description") or ""),
        schema_version=int(metadata.get("schema_version") or 1),
        extends=_names(
            metadata.get("extends") or (), "`extends` must be a list of bundle names", bundle_dir
        ),
        methodology=_read_prose_slot(bundle_dir, "methodology"),
        style=_read_prose_slot(bundle_dir, "style") or _read_prose_slot(bundle_dir, "personality"),
        per_turn=_read_prose_slot(bundle_dir, "per_turn"),
        corpus_paths=tuple(
            str(bundle_dir / path)
            for path in _names(
                _table(raw, "corpus").get("paths") or (),
                "`[corpus].paths` must be a list",
                bundle_dir,
            )
        ),
        retrieval_kind=str(retrieval.get("kind") if isinstance(retrieval, dict) else "none"),
        tools_enabled=_names(
            () if enabled is None else enabled, "`[tools].enabled` must be a list", bundle_dir
        ),
    )
```

Lines 209–210, in `_c3_linearise`. Old:

```python
    if name not in seen and not (bundles_root / name).is_dir():
        name = LEGACY_BUNDLE_NAMES.get(name, name)
```

New:

```python
    if name not in seen:
        name = _known_name(name, bundles_root)
```

Lines 232–259, `list_bundles`. New:

```python
def _names_in(folder: Path, suffix: str = "") -> set[str]:
    if not folder.is_dir():
        return set()
    return {
        child.name.removesuffix(suffix)
        for child in folder.iterdir()
        if child.name.endswith(suffix) and (child / "bundle.toml").is_file()
    }


def list_bundles(bundles_root: Path | None = None) -> list[Bundle]:
    user = _names_in(_bundles_root(bundles_root))
    shipped = _names_in(_SHIPPED_SESSION_BUNDLES)
    for root in _shipped_application_bundle_roots():
        shipped |= _names_in(root, ".bundle")
    bundles: list[Bundle] = []
    for name in sorted(shipped | user):
        with suppress(BundleNotFoundError, BundleShapeError):
            bundles.append(load_bundle(name, bundles_root=bundles_root if name in user else None))
    return bundles
```

Lines 267–280, `bundles_index`. New:

```python
def bundles_index() -> list[dict[str, object]]:
    return [
        {
            "name": bundle.name,
            "description": bundle.description,
            "tools_enabled": list(bundle.tools_enabled),
            "slot_count": sum(map(bool, (bundle.methodology, bundle.style, bundle.per_turn))),
        }
        for bundle in list_bundles()
    ]
```

2. **`topologies/session/prompt_assembly/guidance_bundles/template.py`**, its docstring, lines 3–20. Old:

```python
"""Tiny home-rolled interpolator for the Mad Lib bundle wizard.

the tech spec asks for `{{slot_name}}` substitution and
`{% if slot_name %}...{% endif %}` conditionals — no jinja, no
sandbox concerns. This module ships that in ~40 lines.

Grammar:
  - `{{ slot_name }}` (whitespace optional) inserts the slot value.
  - `{% if slot_name %}<body>{% endif %}` includes `<body>` iff the
    slot value is truthy. Non-nested. A nested `{% if %}` inside
    `<body>` is not supported; the template parser refuses one
    at render time with `TemplateError`.
  - Missing slot in `values` is treated as empty string / falsy.
  - `slots:` YAML-fenced header block is parsed by
    `parse_template_header` — the caller reads slot declarations
    for the wizard prompt loop; the rest of the template is fed to
    `render`.
"""
```

New:

```python
"""Fills the templates of the bundle wizard.

`{{ slot }}` gives the slot's value, and `{% if slot %}…{% endif %}` keeps its body when the slot has
one. A slot with no value is empty, and one condition inside another is refused. The header of a
template declares its slots, which the wizard asks for.
"""
```

Lines 39–68, from `def _truthy` to the end of `_find_all_ifs`. New:

```python
def _is_given(value: object) -> bool:
    return value.strip() != "" if isinstance(value, str) else bool(value)


def render(template: str, values: dict[str, Any]) -> str:
    def kept_body(condition: re.Match[str]) -> str:
        slot, body = condition.groups()
        if "{% if" in body:
            raise TemplateError("nested {% if %} not supported; flatten the template")
        return body if _is_given(values.get(slot)) else ""

    def slot_text(reference: re.Match[str]) -> str:
        value = values.get(reference.group(1))
        return "" if value is None else str(value)

    if "{% if" in template:
        template = _IF_PATTERN.sub(kept_body, template)
    return _SLOT_PATTERN.sub(slot_text, template)
```

3. The baseline:

```
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print|piece H|tech spec|^ +from " topologies/session/prompt_assembly/guidance_bundles/bundles.py topologies/session/prompt_assembly/guidance_bundles/template.py'`
- `sh -c '! grep -n "guidance_bundles/bundles.py" scripts/complexity_baseline.json'`
- Every shipped bundle loads as the last commit loads it. This runs before the commit:

```
git show HEAD:topologies/session/prompt_assembly/guidance_bundles/bundles.py > "$TMPDIR/bundles_before.py"
SUBSTRATE_HOME="$TMPDIR/no-home" uv run --project . python - "$TMPDIR/bundles_before.py" <<'PY'
import runpy
import sys

import msgspec

from topologies.session.prompt_assembly.guidance_bundles import bundles

before = runpy.run_path(sys.argv[1])
old = [msgspec.to_builtins(bundle) for bundle in before["list_bundles"]()]
assert old and old == [msgspec.to_builtins(bundle) for bundle in bundles.list_bundles()]
assert before["bundles_index"]() == bundles.bundles_index()
PY
```

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/guidance_bundles/bundles.py topologies/session/prompt_assembly/guidance_bundles/template.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/guidance_bundles/bundles.py topologies/session/prompt_assembly/guidance_bundles/template.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/bundles tests/orchestration/command_line/test_bundle_wizard.py tests/orchestration/command_line/test_bundle_verbs.py tests/orchestration/prompts/test_prompt_fragment_bundle.py tests/test_server_records_bundles.py tests/test_server_session_patch_bundle.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `re.sub` takes a function, so the matches are not found, reversed and cut by hand. One function reads a list of names, where three blocks did.
- 14: `load_bundle` had 72 lines and `list_bundles` a loop in a loop twice.
- 19: a bundle the list cannot read is passed over, as today; `load_bundle` says why to whoever asks for it by name.

## done criteria

No function of the module is over the limit of complexity.

## notes

The metadata of a bundle may stand under `[bundle]` or at the top of the file. A value under `[bundle]` that is empty gives way to the one at the top, as the chain of `or` had it.

`retrieval_kind` is `"None"` for a bundle that says nothing of retrieval, and stays so. Nothing reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.

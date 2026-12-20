---
id: 574
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 574 — a session opens in named steps

*Committed in substrate-ui.*

## scope

`topology_from_manifest` in `topologies/session/session_management/session_creation/from_manifest.py` names two of its steps: the tools of the session, and whether its driver reaches them over MCP. Its first message has a type.

## prerequisites

- 452, 453 (leave the names `SessionConfig` and `SessionTopology` and their imports)
- 565

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_creation/from_manifest.py`, as card 453 leaves it
- `topologies/session/configuration.py`
- `topologies/session/turn_execution/dispatcher.py`, `SessionTopologyFactory`
- `tests/orchestration/session/test_session_owners.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The steps run in the order they run in: the responder, the MCP configuration, the class of the model, the tools, the context, the baseline.
- Each field of the configuration gets the value it gets today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_creation/from_manifest.py`

### Edits

1. Its imports. Old:

```python
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
```

New:

```python
from topologies.session.events import UserMessage
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
```

Old:

```python
from substrate_tools.background_tasks import TaskTable
```

New:

```python
from substrate_tools.background_tasks import TaskTable
from substrate_tools.tool import Tool
```

2. `continued_session_of`. Old:

```python
    return json.loads(Path(manifest.continued_session).read_text(encoding="utf-8"))  # type: ignore[no-any-return]
```

New:

```python
    continued: dict[str, Any] = json.loads(
        Path(manifest.continued_session).read_text(encoding="utf-8")
    )
    return continued
```

3. `topology_from_manifest`, from its first line to the call of `resolve_driver_context`. New:

```python
def _offers_tools_over_mcp(responders: Responders, manifest: SessionManifest) -> bool:
    session = (manifest.driver, manifest.session_id, manifest.workspace)
    if not responders.mcp_flags(*session):
        return False
    responders.write_mcp_config(*session)
    return True


def _tools_of(
    opening: SessionOpening, manifest: SessionManifest, model_class: str
) -> dict[str, Tool]:
    sessions, responders = opening.sessions, opening.responders
    return session_tool_set(
        manifest,
        model_class=model_class,
        tasks=opening.tasks,
        runs=opening.runs,
        applications=opening.applications(),
        one_shot_runs=opening.one_shot_runs,
        catalog=sessions.catalog,
        names=sessions.names,
        dispatcher=sessions.dispatcher,
        interrupter=sessions.interrupter,
        start_build=functools.partial(
            run_starters.start_build,
            manifest,
            runs=opening.runs,
            tasks=opening.tasks,
            responders=responders,
            ollama_probe=opening.ollama_probe,
            context_cache=responders.context_cache,
        ),
        start_review=functools.partial(
            run_starters.start_review,
            manifest,
            runs=opening.runs,
            responders=responders,
            context_cache=responders.context_cache,
        ),
    )


def topology_from_manifest(
    opening: SessionOpening,
    manifest: SessionManifest,
    first_turn_user_message: UserMessage | None = None,
) -> Topology:
    manifest = expanded_workspace(manifest)
    responders = opening.responders
    responder = responders.responder(
        manifest.driver,
        manifest.driver_params,
        workspace=manifest.workspace,
        session_id=manifest.session_id,
    )
    mcp_on = _offers_tools_over_mcp(responders, manifest)
    model_class = opening.ollama_probe.model_class(manifest.driver)
    session_tools = _tools_of(opening, manifest, model_class)
```

Further down, in the configuration. Old:

```python
        channels=sessions.channels,
```

New:

```python
        channels=opening.sessions.channels,
```

4. `uv run --project . ruff format topologies/session/session_management/session_creation/from_manifest.py`

### Content assertions

- `sh -c '! grep -nE "type: ignore|message: Any" topologies/session/session_management/session_creation/from_manifest.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_creation/from_manifest.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_creation/from_manifest.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/session_creation/from_manifest.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_creation/from_manifest.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_owners.py tests/orchestration/mcp_channel tests/orchestration/registry tests/test_server_session_create.py tests/test_session_tool_suite_composition_228.py tests/test_daemon_uses_standard_121.py tests/test_old_tilde_workspace_159.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_session_owners.py` reads what the opening hands to the configuration, and the tests of the daemon open sessions with tools, a bundle and a `~` workspace.

## rules

- 14: the tools of a session are put together in one function, and the configuration in another.
- 16: the first message is a `UserMessage`, as the configuration says.

## done criteria

No signature of the module holds `Any` for a value whose type is known.

## notes

The configuration itself stays one call with a keyword for each field: the module's work is to say which field of a manifest feeds which setting, and the call is that list.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.

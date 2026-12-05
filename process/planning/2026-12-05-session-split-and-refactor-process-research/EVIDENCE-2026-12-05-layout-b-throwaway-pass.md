# Layout B throwaway empirical pass — result

2026-12-05. The Layout B design paper names a throwaway empirical pass before any chain card dispatches: move three representative files, confirm the surface survives, confirm the move is behaviour-preserving against the hot path. The pass ran against substrate main at `9e0782dc` (with the `substrate.tools` carve-out shim in place) and against the three files `src/substrate/topologies/session/{registry,delegate,bundles}.py` copied into a scratch package `substrate_session_service` at `/private/tmp/claude-501/s/594159757382/scratchpad/layout-b-throwaway/`.

## Rewrites applied to the copies

Each copy's imports were rewritten per Layout B.

### `registry.py`

Two imports. One already absolute, the other an intra-service relative:

| Before | After | Reason |
|---|---|---|
| `from substrate import api` | unchanged | absolute, points to substrate package root; works from any home |
| `from .mcp_channel import McpChannels` | `from substrate.topologies.session.mcp_channel import McpChannels` | mcp_channel will move to `substrate/session/` under Layout B; in the throwaway, the real one at `substrate.topologies.session.mcp_channel` is referenced |

Every other import in registry.py was already absolute and reached below the service layer (`substrate.models`, `substrate.kernel.errors`).

### `bundles.py`

One relative import: `from .naming import check_path_component` → `from substrate.topologies.session.naming import check_path_component`. Same reason.

### `delegate.py`

Six rewrites (five reach outside, one stays intra-service):

| Before | After |
|---|---|
| `from ... import api` | `from substrate import api` |
| `from ...kernel.errors import describe_error` | `from substrate.kernel.errors import describe_error` |
| `from ..tool_loop.tools import TOOL_NAME_DELEGATE, Tool, ToolContext` | `from substrate.tools import TOOL_NAME_DELEGATE, Tool, ToolContext` |
| `from .context_slice import extract_context_slice` | `from substrate.topologies.session.context_slice import extract_context_slice` |
| `from .vocabulary import DELEGATE_SLASH_SOURCE, turn_replies` | `from substrate.topologies.session.vocabulary import DELEGATE_SLASH_SOURCE, turn_replies` |
| `from .registry import ...` | unchanged — intra-service, same package after the move |

## Checks ran

With `PYTHONPATH=$SCRATCH:$PWD/src`:

```
import substrate_session_service.registry as r
import substrate_session_service.bundles as b
import substrate_session_service.delegate as d
```

All three modules loaded. Their public names resolved: `r.SessionRegistry`, `r.SessionManifest`, `r.SessionStatus`; `b.load_bundle`, `b.BundleError`, `b.list_bundles`; `d.make_delegate`.

### Tool class identity through the shim

The central behaviour-preservation claim for the tools carve-out: the shim at `substrate.tools` must present the identical `Tool` class the tool_loop defines, not a parallel one. Verified:

```
substrate.tools.Tool is substrate.topologies.tool_loop.tools.Tool
→ True
```

And the scratch delegate's `Tool`, reached through the shim, is the same object:

```
d.Tool is substrate.tools.Tool is substrate.topologies.tool_loop.tools.Tool
→ True
```

### `make_delegate` signatures agree

`inspect.signature(real_make_delegate) == inspect.signature(scratch_make_delegate)` returns True. Both read:

```
(*, session_registry: 'SessionRegistry', parent_session_id: 'str',
    parent_record_root: 'Path | None' = None, max_depth: 'int' = 5,
    max_children: 'int' = 16, max_total_children: 'int' = 64,
    timeout_seconds: 'float | None' = None) -> 'Tool'
```

### The constructed Tool

Called `make_delegate(session_registry=reg, parent_session_id='abc')` through both paths. Results:

- `type(real_tool) is type(scratch_tool)` → True (both are `substrate.topologies.tool_loop.tools.Tool`).
- `real_tool.name == scratch_tool.name` → True.

### Registry instantiation

`substrate_session_service.registry.SessionRegistry(tmp_root)` instantiates; the root path is managed exactly as the real registry manages it.

### Bundles

`substrate_session_service.bundles.list_bundles()` returns the same bundle entries the real `substrate.topologies.session.bundles.list_bundles()` returns.

## Finding that is an artifact, not a result

`real_tool.args_type is scratch_tool.args_type` returns False. Each `make_delegate` constructs a Tool with an `args_type` that is the `Delegate` Struct defined inside that delegate.py. The copy has its own `Delegate` class at `substrate_session_service.delegate.Delegate`; the real file has its at `substrate.topologies.session.delegate.Delegate`. Two class objects, defined in two modules. Identity fails. This is an artifact of COPY — a real `git mv` carries the Struct definition with the file and preserves one class object. In the real Layout B move, there is one `Delegate` Struct, reached through one new path. The scratch pass cannot test this; it is a `git mv` property Python enforces by construction.

## What the pass shows

The three files survive the move in the sense needed for Layout B: their relative imports convert cleanly to absolute Layout B paths, they load, their factory signatures agree with the originals, their outputs are the identical Tool class, SessionRegistry instantiates, bundles lists. The tools carve-out shim preserves `Tool` class identity across the import boundary. The paper's "proof of life" gate is cleared.

## What the pass does not show

- It does not run the full session CI test suite against the scratch tree. That would need mcp_channel and naming also co-located in the scratch, plus a sys.modules-aware test runner. The real move carries this for free.
- It does not exercise the parked-session resume through a SessionRegistry-dependent path. The parked-session topology (`scripts/gen_parked_session_record.py`) does not use SessionRegistry.
- It does not probe `tool_loop.substrate_tools.py:839`'s function-local `from ..session.registry import SessionStatus`. That edge becomes upward once the service lands at top level, and r4:577's callback cure (step 4 of the chain) is what removes the edge properly.

## What stays on main through this pass

`1ce5fc01` (the `substrate.tools` + `substrate.tools.background` shim) and `9e0782dc` (the first importer migration, `session/vocabulary.py`'s three tool-name constants) landed before this pass ran. Both are expand-phase additions (the shim is purely additive; the single-importer migration repoints one of 96 lines and is byte-identical in behaviour). The pass was feasible because of the shim: without `substrate.tools` already resolving, delegate.py's rewrite could not reach it.

## What runs next

The remaining tools carve-out (95 importers in substrate + 12 for `tool_loop.background` + 2 in substrate-ui's `substrate_boundary.py`, plus the physical move of definitions from `topologies/tool_loop/tools.py` and `.../background.py` into `substrate/tools/`, plus the `substrate.tools` layer addition to `pyproject.toml`) runs through the paradigm: one sprint card, dispatched to a fresh Sonnet Worker in a paired worktree.

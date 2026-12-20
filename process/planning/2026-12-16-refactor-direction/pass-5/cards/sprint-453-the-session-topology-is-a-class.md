---
id: 453
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 453 — the session topology is a class

*Committed in substrate-ui.*

## scope

`topologies/session/topology.py`, from `topology_definition.py`, holds `class SessionTopology(Topology)`, whose constructor takes a `SessionConfig`, builds the parts and hands them to `Topology`. Every caller of `session_topology(config)` calls the class, and the function goes.

## prerequisites

- 413, 414, 418, 419 (leave the callers outside the session with `session_topology(config=SessionConfig(…))`)
- 451 (leaves the function this card replaces)
- 452 (changes the same callers and `.importlinter`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "Comment 31, the form of a topology"
- `topologies/session/topology_definition.py`, as cards 442 to 452 leave it
- `topologies/session/build_and_review_runs/build.py` and `review.py`
- `topologies/session/session_management/session_creation/from_manifest.py`
- `.importlinter`, the three places that name `topology_definition`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The session has the parts it had, in their order, and every committed record stays.
- The argument keeps its name, `config`, so a call changes in its first word alone.
- `session_topology_factory`, `ci_session_topology` and `parked_session_topology` are other names, and stay.

## artifact contract

### Files created

- `topologies/session/topology.py`, by `git mv`

### Files modified

- `topologies/session/topology_definition.py`, removed by the move
- every `.py` file that names the module or the function, by the command
- `topologies/session/build_and_review_runs/build.py` and `review.py`, one name each
- `.importlinter`, three names; `WORKING_AGREEMENT.md`, three rows; `launch/manifests/daily.manifest.toml`, its comment

### Edits

1. The move and the names:

```
git mv topologies/session/topology_definition.py topologies/session/topology.py
git grep -lzP '\btopologies\.session\.topology_definition\b|(?<![\w/])session_topology(?!\w)' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' |
  xargs -0 perl -pi -e 's/\btopologies\.session\.topology_definition\b/topologies.session.topology/g; s{(?<![\w/])session_topology(?!\w)}{SessionTopology}g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

2. **`topologies/session/topology.py`**, its docstring, after the command. Old:

```python
"""Session topology: the daily-driver tool loop, paused between turns.

`SessionTopology` registers a session's Producers and Triggers in a fixed order and sets its
termination: `any_of(pause_await_input(on Returned, resume_condition="UserMessage"),
finalise_on("SessionEnded"))`. A policy with an `all_completed` member is refused: a paused
Producer's ProducerStarted has no durable end, so a pausable topology on `all_completed` hangs on
resume.
"""
```

New:

```python
"""`SessionTopology`: a conversation with a model that may use tools, paused between its turns.

Its policy pauses the run when a turn has returned and ends it when the session has ended. A policy
with an `all_completed` member is refused: a paused Producer has no end on the record, so a session
that waits for every end would hang when it resumes.
"""
```

Its last part, from the comment to the end of the file. The comment goes (comment 31), and so does `__all__ = ["SessionTopology"]` with the two blank lines before it. Old, the function as the command leaves it:

```python
def SessionTopology(config: SessionConfig) -> Topology:
    first_message = first_message_of(config)
    facts = session_facts(config)
    producers = session_producers(config, facts, first_message)
    termination = session_termination(config)
    refuse_all_completed(termination)
    return Topology(
        producers=tuple(producers.registered()),
        views=SESSION_VIEWS,
        triggers=tuple(session_triggers(config, facts, producers)),
        initial=(Initial(producers.session_prompt, {}),),
        termination=termination,
        includes=() if config.run is None else (ReportTopology(config.run),),
    )
```

New:

```python
class SessionTopology(Topology):
    def __init__(self, config: SessionConfig) -> None:
        first_message = first_message_of(config)
        facts = session_facts(config)
        producers = session_producers(config, facts, first_message)
        termination = session_termination(config)
        refuse_all_completed(termination)
        super().__init__(
            producers=tuple(producers.registered()),
            views=SESSION_VIEWS,
            triggers=tuple(session_triggers(config, facts, producers)),
            initial=(Initial(producers.session_prompt, {}),),
            termination=termination,
            includes=() if config.run is None else (ReportTopology(config.run),),
        )
```

3. **`topologies/session/build_and_review_runs/build.py`**. Old:

```python
    factory = SessionTopology(config=cfg)
    root = records / run_id
    session = RunSession(session_id=session_id, role=RunRole.WORKER, record_root=str(root))
    table.start(parent, run_id, TOOL_NAME_BUILD, [session], factory, root, ctx)
```

New:

```python
    topology = SessionTopology(cfg)
    root = records / run_id
    session = RunSession(session_id=session_id, role=RunRole.WORKER, record_root=str(root))
    table.start(parent, run_id, TOOL_NAME_BUILD, [session], topology, root, ctx)
```

**`topologies/session/build_and_review_runs/review.py`**. Old:

```python
        factory = SessionTopology(config=cfg)
```

New:

```python
        topology = SessionTopology(cfg)
```

Old:

```python
        table.start(parent, rid, TOOL_NAME_REVIEW, [session], factory, root, ctx)
```

New:

```python
        table.start(parent, rid, TOOL_NAME_REVIEW, [session], topology, root, ctx)
```

4. **`.importlinter`**, in `session-layers`. Old:

```ini
 : termination : topology_definition : triggers.ending_message :
```

New:

```ini
 : termination : topology : triggers.ending_message :
```

In `topology-pieces-not-launchers` and in `analysis-independent-of-session-runtime`, the line stands once in each. Old:

```ini
	topologies.session.topology_definition
```

New:

```ini
	topologies.session.topology
```

5. **`launch/manifests/daily.manifest.toml`**, line 2, in its comment. Old:

```
# Wraps session_topology (session/__init__.py:286).
```

New:

```
# Wraps SessionTopology (topologies/session/topology.py).
```

6. **`WORKING_AGREEMENT.md`**, the row of the topology. Old:

```
| `session_topology(config=...)`: which Producers, Views, Triggers and termination a session registers, in what order | `topologies/session/topology_definition.py` | Hides the registration order (Producers, then Triggers, then a run session's report fragment),
```

New:

```
| `SessionTopology(config)`: which Producers, Views, Triggers and termination a session registers, in what order | `topologies/session/topology.py` | Hides the registration order (Producers, then Triggers, then the `ReportTopology` a run session includes),
```

Every other mention, by the command:

```
perl -pi -e 's#topologies/session/topology_definition\.py#topologies/session/topology.py#g; s/`session_topology`/`SessionTopology`/g' WORKING_AGREEMENT.md
```

### Content assertions

- `test ! -e topologies/session/topology_definition.py`
- `sh -c '! git grep -nP "topology_definition|(?<![\w/])session_topology(?!\w)" -- "*.py" "*.toml" .importlinter WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "NOTE" topologies/session/topology.py'`
- `uv run --project . python -c 'from substrate import Topology; from topologies.session.topology import SessionTopology; assert issubclass(SessionTopology, Topology) and "__init__" in vars(SessionTopology)'`
- `git diff --exit-code -- tests/orchestration/fixtures web/vocabulary`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/topology.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/session_runs tests/orchestration/registry tests/orchestration/prompts tests/orchestration/fixtures tests/orchestration/applications tests/orchestration/test_modules_import_alone.py tests/test_installed_substrate_boundary.py tests/test_quit_clocks_519.py tests/test_quit_queued_turn_699.py tests/test_end_interrupts_running_turn_107.py tests/test_shutdown_interrupts_running_turn_101.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_session_topology_order.py` pins every part of four sessions, and the pinned records compare whole runs.

## rules

- 13 and 15: the form every topology has: one named class, its constructor in sight, its parts instances.
- 17: `factory` named a topology, and takes its name.

## done criteria

`SessionTopology(config)` is the one way to build a session's topology.

## notes

The refusal in `termination.py` begins with the name of what refuses, and the command changes it there: "SessionTopology termination policy contains `all_completed`". No test and no code reads that word of the text.

The command does not touch a path, `/session_topology`, nor a longer name. Three test files keep `session_topology` in their own names; `app-tests-session` names them.

`SessionTopology(config)` runs itself, as any Topology does. The threads of a turn and of a held run hand it to a `Runtime`, because they need the run while it goes on.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module moved and its function made a class, the callers by one command, one concept.

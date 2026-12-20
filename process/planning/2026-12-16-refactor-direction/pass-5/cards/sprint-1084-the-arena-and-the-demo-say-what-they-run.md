---
id: 1084
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1084 — the arena and the demo say what they run

## scope

`Dockerfile.arena` opens with one description of the image and holds no other comment. `demo.sh` calls what it walks through example topologies, as everything else does now.

## prerequisites

- 161 (changes the paths in `demo.sh`)
- 178 (makes `Dockerfile.arena` copy `example_topologies/`)
- 1081 (the image copies a `src/` without the old paths)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `Dockerfile.arena`, as card 178 leaves it
- `demo.sh`, as card 161 leaves it
- `scripts/run_tool_agent.py`, its imports

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No instruction of the image changes, and no command of the demo.

## artifact contract

### Files created

- none

### Files modified

- `Dockerfile.arena`
- `demo.sh`

### Edits

**`Dockerfile.arena`**, the whole file. New:

```dockerfile
# The image in which scripts/agent_arena.py lets a model use the file and shell tools freely.
#
#   docker build -f Dockerfile.arena -t substrate-arena .
#
# Each task runs in a container of its own, whose /arena is thrown away with it, so a command that
# destroys files costs nothing and a crash can be read from the record. It is for tests alone: the
# tools are made to run on a person's own machine. The model stays on the host, where Ollama answers
# at the address in OLLAMA_BASE_URL. The dependencies are installed from the lockfile, with the
# packages of src/ and example_topologies/; the container runs scripts/run_tool_agent.py with the
# arguments it is given.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /substrate

COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY example_topologies ./example_topologies
RUN uv sync --extra openai-compat --no-dev --frozen

COPY scripts ./scripts

RUN mkdir -p /arena
ENV OLLAMA_BASE_URL=http://host.docker.internal:11434

ENTRYPOINT ["uv", "run", "python", "scripts/run_tool_agent.py"]
```

**`demo.sh`**, lines 4–10, as card 161 leaves them. Old:

```bash
# A walk through what Substrate does, over the committed records of three examples.
```

New:

```bash
# A walk through what Substrate does, over the committed records of three example topologies.
```

Old:

```bash
# Each record is what one run of an example left. The Producers were deterministic stand-ins, so
```

New:

```bash
# Each record is what one of their runs left. The Producers were deterministic stand-ins, so
```

### Content assertions

- The image has the instructions it had:

```
sh -c 'git show HEAD:Dockerfile.arena | grep -E "^[A-Z]" > "${TMPDIR:-/tmp}/arena-before.txt"; grep -E "^[A-Z]" Dockerfile.arena | diff "${TMPDIR:-/tmp}/arena-before.txt" -'
```

- `sh -c '! sed -n "/^FROM/,\$p" Dockerfile.arena | grep -n "^#"'`
- Everything the image copies is there, and the script it runs imports no more than that:

```
sh -c 'for name in $(grep "^COPY" Dockerfile.arena | sed -E "s/^COPY //; s/ [^ ]+$//"); do test -e "$name" || exit 1; done; ! grep -nE "^(from|import) (tests|research)" scripts/run_tool_agent.py'
```

### Command exit codes

- `bash -n demo.sh` returns 0
- `uv run --locked --extra dev --python 3.12 bash demo.sh` returns 0

## observation contract

`demo.sh` runs whole: it tails and replays three committed records, finds the Producer of the artifact and runs the conformance suite without its speed check. Where Docker runs, `docker build -f Dockerfile.arena -t substrate-arena .` and `docker run --rm substrate-arena --help` show the arguments of the script.

## rules

- 8, as it applies to a script: the description at the top says what the file does, and tells no history.

## done criteria

Both files name folders, scripts and commands that exist.

## notes

The old text of the image told how a tool's large answer once stopped a loop. `docs/tool-loop/tool-loop-agent.md`, section 7, has that.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.

#!/usr/bin/env bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# Runs the Ubuntu half of .github/workflows/ci.yml on this machine, in Docker.
#
# Usage: scripts/ci_local_ubuntu.sh [3.12 3.13 3.14]   (default: 3.12)
#
# The repository is mounted read-only and copied into the container, so nothing in the working tree is
# written. On Apple silicon the container runs linux/arm64, where the hosted run has x86_64;
# DOCKER_PLATFORM=linux/amd64 runs that one, emulated and slowly. The tests with a live model are
# skipped, as they are there. The image is the full one, because the slim one has no git, which the
# tests of the workspaces need.
set -u
cd "$(dirname "$0")/.."
if [ $# -gt 0 ]; then versions=("$@"); else versions=(3.12); fi
platform="${DOCKER_PLATFORM:-}"
overall=0
summary=()
for py in "${versions[@]}"; do
  echo "=== gates (docker ubuntu, py${py}) ==="
  img="ghcr.io/astral-sh/uv:python${py}-bookworm"
  if docker run --rm ${platform:+--platform "$platform"} -v "$(pwd):/src:ro" "$img" sh -c '
      set -e
      cp -r /src /w && cd /w
      uv venv --python '"${py}"' >/dev/null 2>&1 || uv venv
      uv pip install -q -e ".[dev]"
      uv run ruff check
      uv run ruff format --check
      uv run mypy
      uv run python -m pytest -q
      uv run lint-imports
      uv run substrate conformance --no-perf
    '; then
    summary+=("ubuntu py${py}: PASS")
  else
    summary+=("ubuntu py${py}: FAIL")
    overall=1
  fi
done
echo
echo "=== docker ubuntu matrix summary ==="
printf '%s\n' "${summary[@]}"
exit ${overall}

#!/usr/bin/env bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# Runs the checks of .github/workflows/ci.yml on this machine, once for each Python version.
#
# Usage: scripts/ci_local.sh [3.12 3.13 3.14]   (default: all three)
#
# It is the project's gate: the gates are green when it exits 0. For each version it runs the linter,
# the format check, the type checker, the tests, the import contracts and the conformance suite, in an
# environment of its own, so that a dependency nobody declared fails here as it does there. Then it
# checks that no file under _deprecated/ was deleted. Unlike the hosted run, it covers this machine's
# system alone (scripts/ci_local_ubuntu.sh covers Linux), and it runs the tests with a live model when
# Ollama answers.
set -u
cd "$(dirname "$0")/.."
if [ $# -gt 0 ]; then versions=("$@"); else versions=(3.12 3.13 3.14); fi

overall=0
summary=()
for py in "${versions[@]}"; do
  echo "=== gates (local, py${py}) ==="
  fail=""
  for gate in "ruff check" "ruff format --check" "mypy" "python -m pytest" "lint-imports" "substrate conformance --no-perf"; do
    echo "--- ${gate}"
    if ! uv run --isolated --python "${py}" --extra dev ${gate}; then
      fail="${fail}[${gate}] "
      overall=1
    fi
  done
  if [ -z "${fail}" ]; then
    summary+=("py${py}: PASS")
  else
    summary+=("py${py}: FAIL ${fail}")
  fi
done
echo
echo "=== _deprecated/ preservation guard ==="
if ! bash scripts/check_deprecated_preserved.sh; then
  overall=1
  summary+=("deprecated-guard: FAIL")
else
  summary+=("deprecated-guard: PASS")
fi
echo
echo "=== local CI matrix summary ($(uname -s) $(uname -m)) ==="
printf '%s\n' "${summary[@]}"
exit ${overall}

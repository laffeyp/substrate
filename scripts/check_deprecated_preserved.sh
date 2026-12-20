#!/usr/bin/env bash
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
# Checks that no commit deleted a file under a _deprecated/ folder.
#
# Usage: scripts/check_deprecated_preserved.sh
#
# It names each such file that SUBSTRATE_DEPRECATED_GUARD_BASE (default origin/main) holds and HEAD
# does not, and exits 1 when it names any. Those folders keep what was retired, because reviews and
# postmortems cite it. When the base is not in this clone it says so and exits 0. With
# SUBSTRATE_ALLOW_DEPRECATED_DELETION=1 it checks nothing, for the one commit in which the Architect
# has ruled that a file may go. Run by scripts/ci_local.sh and CI.
set -u

BASE="${SUBSTRATE_DEPRECATED_GUARD_BASE:-origin/main}"

if [ "${SUBSTRATE_ALLOW_DEPRECATED_DELETION:-0}" = "1" ]; then
  echo "check_deprecated_preserved: SUBSTRATE_ALLOW_DEPRECATED_DELETION=1 — skipping."
  exit 0
fi

if ! git rev-parse --verify "${BASE}" >/dev/null 2>&1; then
  echo "check_deprecated_preserved: base ref '${BASE}' not resolvable; skipping."
  exit 0
fi

deleted=$(git diff --diff-filter=D --name-only "${BASE}"...HEAD 2>/dev/null | grep '_deprecated/' || true)

if [ -n "${deleted}" ]; then
  echo "check_deprecated_preserved: FAIL — files under _deprecated/ were deleted between ${BASE} and HEAD:"
  echo "${deleted}" | sed 's/^/  - /'
  echo
  echo "AGENTS.md hard rule 12: the audit trail is the work. Restore the deleted files, or"
  echo "record an Architect ruling in process/BLACKBOARD.md ## Decisions naming this"
  echo "deprecation-pruning and set SUBSTRATE_ALLOW_DEPRECATED_DELETION=1 for the specific"
  echo "commit that lands the removal."
  exit 1
fi

echo "check_deprecated_preserved: PASS — no _deprecated/ file deletions between ${BASE} and HEAD."
exit 0

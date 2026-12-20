#!/usr/bin/env bash
# Checks that no source file compares a status with a string in quotes.
#
# Usage: check_status_literals.sh <path>...
#
# It reads the .py, .ts and .tsx files under each path, prints every line that compares a status word
# in single or double quotes with ==, !=, === or !==, and exits 1 when it prints any. A status is
# compared with its enum, because a string goes on matching nothing after a rename. Tests are not
# given to it: a test that holds a JSON body's "status" to its wire string checks the contract. Run
# by the commit hooks of substrate and substrate-ui.
set -u
WORDS='ended|parked|interrupted|running|exited|stopped|incomplete|paused|finalised|failed|live'
RE="[=!]==? *[\"'](${WORDS})[\"']|[\"'](${WORDS})[\"'] *[=!]==?"
if grep -rnE --include='*.py' --include='*.ts' --include='*.tsx' \
     --exclude='*.gen.ts' --exclude='reveal_component.ts' --exclude-dir=dist --exclude-dir=node_modules \
     "$RE" "$@" 2>/dev/null; then
  echo "  ^^ Compare against SessionStatus.* / TaskStatus.* / RunStatus.* (or the generated client enums) instead."
  exit 1
fi
exit 0

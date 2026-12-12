#!/usr/bin/env bash
# Plan section 7: string loads are banned outside src/substrate/cli/. A grep over `git ls-files`
# (never the working tree) for import_module, __import__ and spec_from_file_location. The
# `importlib` package itself is allowed: importlib.metadata and importlib.resources load no
# module by name.
# Usage: check_string_loads.sh   (exit 1 and print file:line for each hit)
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
FILES="$(git ls-files -- 'src/substrate/*.py' ':(exclude)src/substrate/cli')"
if [ -z "$FILES" ]; then
  echo "check_string_loads: no tracked .py file under src/substrate outside cli/"
  exit 1
fi
RE='(^|[^A-Za-z0-9_])(import_module|__import__|spec_from_file_location)([^A-Za-z0-9_]|$)'
HITS="$(printf '%s\n' "$FILES" | tr '\n' '\0' | xargs -0 grep -nE "$RE" /dev/null)"
if [ -n "$HITS" ]; then
  echo "$HITS"
  echo "  ^^ string loads (import_module, __import__, spec_from_file_location) are allowed only in src/substrate/cli/."
  exit 1
fi
exit 0

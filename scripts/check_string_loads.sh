#!/usr/bin/env bash
# Checks that only src/substrate_command_line/ loads a module by a name in a string.
#
# Usage: check_string_loads.sh
#
# It reads every .py file tracked under src as the git index holds it, not as the working tree does,
# prints the file and line of each import_module, __import__ and spec_from_file_location, and exits 1
# when it prints any or finds no file to read. `importlib` itself is allowed: importlib.metadata and
# importlib.resources load no module by name. Run by the commit hook and CI.
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
FILES="$(git ls-files -- 'src/*.py' ':(exclude)src/substrate_command_line')"
if [ -z "$FILES" ]; then
  echo "check_string_loads: no tracked .py file under src outside src/substrate_command_line/"
  exit 1
fi
RE='(^|[^A-Za-z0-9_])(import_module|__import__|spec_from_file_location)([^A-Za-z0-9_]|$)'
HITS="$(git grep --cached -nE "$RE" -- 'src/*.py' ':(exclude)src/substrate_command_line')"
if [ -n "$HITS" ]; then
  echo "$HITS"
  echo "  ^^ string loads (import_module, __import__, spec_from_file_location) are allowed only in src/substrate_command_line/."
  exit 1
fi
exit 0

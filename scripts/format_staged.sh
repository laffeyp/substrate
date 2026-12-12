#!/usr/bin/env bash
# Format the Python files staged in the current repository and stage the result: `ruff format` wraps
# the code, scripts/wrap_comments.py wraps comments and docstrings. Run first by the commit hooks of
# substrate and substrate-ui, so nobody wraps a line by hand. A file staged in part is left as it is,
# because staging it again would take in the rest; the checks that follow name it if it needs work.
set -euo pipefail

KERNEL="$(cd "$(dirname "$0")/.." && pwd)"
PARTLY_STAGED="$(git diff --name-only -- '*.py')"
files=()
while IFS= read -r file; do
  [ -n "$file" ] || continue
  grep -qxF -- "$file" <<<"$PARTLY_STAGED" || files+=("$file")
done < <(git diff --cached --name-only --diff-filter=ACMR -- '*.py')
[ "${#files[@]}" -eq 0 ] && exit 0

in_kernel() { uv run --project "$KERNEL" "$@"; }
in_kernel ruff format --quiet --force-exclude "${files[@]}"
in_kernel python "$KERNEL/scripts/wrap_comments.py" "${files[@]}"
git add -- "${files[@]}"

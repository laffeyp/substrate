#!/usr/bin/env bash
# Format the files staged in the current repository and stage the result. strip_comments.py removes
# every comment below the top of a file, `ruff format` and Prettier wrap the code, and
# wrap_comments.py wraps the comment at the top. Run first by the commit hooks of substrate and
# substrate-ui. A file staged in part is left as it is, because staging it again would take in the
# rest; the checks that follow name it. Files .prettierignore names are generated or frozen.
set -euo pipefail

KERNEL="$(cd "$(dirname "$0")/.." && pwd)"
in_kernel() { uv run --project "$KERNEL" "$@"; }

# Fill `files` with the wholly staged files that match the patterns given.
staged() {
  local partly
  partly="$(git diff --name-only -- "$@")"
  files=()
  while IFS= read -r file; do
    [ -n "$file" ] || continue
    grep -qxF -- "$file" <<<"$partly" || files+=("$file")
  done < <(git diff --cached --name-only --diff-filter=ACMR -- "$@")
}

staged '*.py'
if [ "${#files[@]}" -gt 0 ]; then
  in_kernel python "$KERNEL/scripts/strip_comments.py" "${files[@]}"
  in_kernel ruff format --quiet --force-exclude "${files[@]}"
  in_kernel python "$KERNEL/scripts/wrap_comments.py" "${files[@]}"
  git add -- "${files[@]}"
fi

[ -f .prettierrc.json ] || exit 0
staged '*.js' '*.cjs' '*.mjs' '*.css'
if [ "${#files[@]}" -gt 0 ]; then
  in_kernel python "$KERNEL/scripts/strip_comments.py" "${files[@]}"
  git add -- "${files[@]}"
fi

staged '*.ts' '*.tsx'
formatted=()
for file in ${files[@]+"${files[@]}"}; do
  git -c core.excludesFile="$PWD/.prettierignore" check-ignore --quiet --no-index "$file" ||
    formatted+=("$file")
done
if [ "${#formatted[@]}" -gt 0 ]; then
  in_kernel python "$KERNEL/scripts/strip_comments.py" "${formatted[@]}"
  node_modules/.bin/prettier --write --log-level warn "${formatted[@]}"
  in_kernel python "$KERNEL/scripts/wrap_comments.py" "${formatted[@]}"
  node_modules/.bin/prettier --write --log-level warn "${formatted[@]}"
  git add -- "${formatted[@]}"
fi

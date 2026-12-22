#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
repo_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
  for py_dir in /opt/homebrew/bin /usr/local/bin /usr/bin; do
    if [ -x "$py_dir/python3" ] && "$py_dir/python3" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then
      PATH="$py_dir:$PATH"
      export PATH
      break
    fi
  done
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1 || { echo 'Python 3.10+ is required.' >&2; exit 1; }
py_bin_dir=$(dirname -- "$(command -v python3)")
if [ "$(command -v git 2>/dev/null || true)" = "/usr/bin/git" ] && [ -x /Library/Developer/CommandLineTools/usr/bin/git ] && [ "$py_bin_dir" != "/usr/bin" ]; then
  PATH="$py_bin_dir:/Library/Developer/CommandLineTools/usr/bin:$PATH"
  export PATH
fi
node -e 'const [major, minor] = process.versions.node.split(".").map(Number); process.exit(major > 18 || (major === 18 && minor >= 13) ? 0 : 1)' 2>/dev/null ||
  { echo 'Node.js 18.13+ is required.' >&2; exit 1; }

for req_dir in "$repo_dir/scripts" "$repo_dir/skills" "$repo_dir/docs" "$repo_dir/docs/maintainers"; do
  [ ! -L "$req_dir" ] || { echo "$req_dir: directory must not be a symbolic link" >&2; exit 1; }
done
for req_file in harnesses.json packs.json vendor.json README.md THIRD_PARTY_NOTICES.md; do
  [ ! -L "$repo_dir/$req_file" ] || { echo "$repo_dir/$req_file: file must not be a symbolic link" >&2; exit 1; }
done
for skill_dir in "$repo_dir"/skills/*; do
  [ ! -L "$skill_dir" ] || { echo "$skill_dir: skill directory must not be a symbolic link" >&2; exit 1; }
  [ ! -L "$skill_dir/scripts" ] || { echo "$skill_dir/scripts: skill scripts directory must not be a symbolic link" >&2; exit 1; }
done
for check_root in "$repo_dir/scripts" "$repo_dir/skills" "$repo_dir/docs/maintainers"; do
  [ -e "$check_root" ] || continue
  symlinks=$(find "$check_root" -type l -print)
  if [ -n "$symlinks" ]; then
    printf '%s\n' "$symlinks" | sed 's/$/: symbolic link is not allowed/' >&2
    exit 1
  fi
done
if [ -e "$repo_dir/.git" ]; then
  tracked_files=$(git -C "$repo_dir" ls-files)
  status=0
  printf '%s\n' "$tracked_files" | grep -iE '(^|/)__pycache__(/|$)|\.py[co]$' >&2 || status=$?
  if [ "$status" -eq 0 ]; then
    echo "Tracked Python bytecode is not allowed." >&2
    exit 1
  elif [ "$status" -gt 1 ]; then
    exit "$status"
  fi
else
  found_pyc=$(find "$repo_dir" \( -iname '__pycache__' -o -iname '*.pyc' -o -iname '*.pyo' \) -print)
  if [ -n "$found_pyc" ]; then
    printf '%s\n' "$found_pyc" >&2
    echo "Python bytecode is not allowed." >&2
    exit 1
  fi
fi

python3 -B -I "$repo_dir/scripts/check.py"
python3 -B -I "$repo_dir/scripts/check_comments.py"
python3 -B -I -m unittest discover -q -s "$repo_dir/scripts" -p 'test_*.py'
set -- "$repo_dir"/docs/maintainers/test_*.py
if [ -f "$1" ]; then
  python3 -B -I -m unittest discover -q -s "$repo_dir/docs/maintainers" -p 'test_*.py'
fi
for scripts_dir in "$repo_dir"/skills/*/scripts; do
  [ -d "$scripts_dir" ] || continue
  set -- "$scripts_dir"/test_*.py
  if [ -f "$1" ]; then
    python3 -B -I -m unittest discover -q -s "$scripts_dir" -p 'test_*.py'
  fi
  for test_file in "$scripts_dir"/test*.mjs; do
    [ -f "$test_file" ] || continue
    node --test "$test_file"
  done
done

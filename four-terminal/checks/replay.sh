#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
py="${PYTHON:-python3}"; cxx="${CXX:-clang++}"
dir=$(mktemp -d "${TMPDIR:-/tmp}/rc4.XXXXXXXX")
printf 'Output directory %s\n' "$dir"
"$py" -c 'import sys,numpy,sympy; assert __debug__ and sys.version_info >= (3,10); print(sys.version, numpy.__version__, sympy.__version__)'
"$cxx" -std=c++17 -O3 -ftrapv -Wall -Wextra -Werror parallel.cpp -o "$dir/verify"
"$dir/verify" 0 1 >"$dir/free.log"
gzip -dc cert/joint.txt.gz | "$dir/verify" 2 3 >"$dir/joint.log"
for f in partitions templates specialize constraints powers visible;do
    "$py" "$f.py" >"$dir/$f.log"
done
for f in free joint partitions templates specialize constraints powers visible; do
    cmp "$dir/$f.log" "expected/$f.log"
    echo "PASS $f"
done
echo 'Exact certificate checks reproduced. The optional Lean checks are separate.'

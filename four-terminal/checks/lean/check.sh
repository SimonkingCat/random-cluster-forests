#!/usr/bin/env bash
# Supply a Lean 4.33.1 executable and a LEAN_PATH containing built Mathlib.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dir=$(mktemp -d "${TMPDIR:-/tmp}/lean4.XXXXXXXX")
export LEAN_PATH="$dir:$LEAN_PATH"
cd "$dir"
for n in Joint171 Audit171;do
    cp "$here/$n.lean" .
    "$LEAN" -DautoImplicit=false -DrelaxedAutoImplicit=false -DwarningAsError=true -j2 -s65536 -o "$n.olean" "$n.lean"
done >results.log 2>&1 || { cat results.log; exit 1; }
cmp results.log "$here/../expected/lean.log"
cat results.log

#!/usr/bin/env bash
# A fresh local build. Never writes over the PDFs distributed with the manuscript.
set -euo pipefail
cd "$(dirname "$0")/paper"
export SOURCE_DATE_EPOCH=946684800 FORCE_SOURCE_DATE=1 max_print_line=12000
dir=$(mktemp -d "../build.XXXXXXXX")
build_one() {
    local mode="$1" f="$2"
    local -a opts=()
    if [[ "$mode" = "-pdf" ]]; then
        opts+=('-usepretex=\ifdefined\pdftrailerid\pdftrailerid{}\fi')
    fi
    latexmk "$mode" -g -interaction=nonstopmode -halt-on-error -recorder \
      "-outdir=$dir" ${opts[@]+"${opts[@]}"} "$f.tex" >"$dir/$f.stdout.log" 2>&1 || {
        tail -35 "$dir/$f.stdout.log"; exit 1; }
    test -s "$dir/$f.pdf"
    if grep -En 'undefined references|multiply defined|multiply-defined|Missing character|Overfull|LaTeX Error|Rerun to get cross-references' "$dir/$f.log";then exit 1;fi
    printf 'Built %s/%s.pdf\n' "$dir" "$f"
}
case "${1:-main}" in
    main) build_one -pdf boundary ;;
    guide) build_one -xelatex guide-cn ;;
    both) build_one -pdf boundary; build_one -xelatex guide-cn ;;
    *) printf 'Use main, guide or both\n' >&2; exit 2 ;;
esac

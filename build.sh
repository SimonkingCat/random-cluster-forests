#!/bin/sh
# From a fresh build directory, run BibTeX and resolve all cross-references.
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d "./build.XXXXXX")
echo "Building in $out"
export SOURCE_DATE_EPOCH=1797724800
export FORCE_SOURCE_DATE=1
cp paper/forests.tex paper/connectivity.tex paper/gains.tex paper/references.bib "$out/"
(
    cd "$out"
    run_tex() {
        pdflatex -no-shell-escape -recorder -halt-on-error -file-line-error \
            -interaction=nonstopmode forests.tex > "$1.log" || {
            tail -n 35 "$1.log"
            exit 1
        }
    }
    run_tex first
    bibtex forests > bibliography.log || { cat bibliography.log; exit 1; }
    run_tex second
    run_tex final
    if grep -E 'undefined|Rerun to get cross-references|Missing character|Overfull|LaTeX Error' forests.log; then
        echo 'Inspect the final log.' >&2
        exit 1
    fi
)
printf 'Compiled %s/forests.pdf\n' "$out"

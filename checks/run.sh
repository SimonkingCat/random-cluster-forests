#!/bin/sh
# Rebuild the exact checks for Sections 7-9. Every run uses new scratch space.
set -eu
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
mode=${1:-all}
case "$mode" in
  forest) n=8 ;;
  chain|small) n=9 ;;
  finite|all) n=10 ;;
  *) echo 'usage: checks/run.sh [all|small|forest|chain|finite]' >&2; exit 2 ;;
esac
python=${PYTHON:-python3}
compiler=${CXX:-c++}
threads=${THREADS:-8}
out=$(mktemp -d "${TMPDIR:-/tmp}/rc-forests.XXXXXXXX")
cd "$out"
out=$PWD
echo "Working directory: $out"
compile() {
  "$compiler" -std=c++17 -O3 -pthread "$here/$1.cpp" -o "$2"
}
"$python" -B "$here/boundary.py" >boundary.log
compile atlas atlas
./atlas "$n" 5 >atlas.log
tail -1 atlas.log
if [ "$mode" = all ] || [ "$mode" = small ] || [ "$mode" = chain ]; then
  echo "Checking the chain inequalities"
  compile chain/sieve sieve
  compile chain/generate generate
  ./sieve "$out" 3 9 5 >sieve.log 2>exceptions.txt
  ./generate exceptions.txt >pairs.txt 2>chain-direct.log
  "$python" -B "$here/chain/verify.py" exceptions.txt pairs.txt >verify.log
  tail -3 verify.log
fi
if [ "$mode" = all ] || [ "$mode" = small ] || [ "$mode" = forest ]; then
  echo "Checking the cycle matrices"
  f="$here/forest"
  compile forest/form form
  compile forest/direct forest-direct
  "$python" -B "$f/list.py" "$out" 8 >list.txt 2>list.log
  ./form one list.txt >multi.txt
  "$python" -B "$f/report.py" multi.txt list.txt negative.txt >report.log
  ./form pairs negative.txt >nb.txt
  ./forest-direct multi.txt nb.txt >forest-direct.log 2>&1
  "$python" -B "$f/audit.py" "$out" multi.txt nb.txt "$f/certificates.txt" 8 >audit.log
  "$python" -B "$f/test.py" >test.log
  tail -4 audit.log
fi
if [ "$mode" = all ] || [ "$mode" = finite ]; then
  echo "Checking ordinary covariance"
  for p in filter cov ten direct front extend; do compile "finite/$p" "$p"; done
  ./filter >filter.log
  ./ten 19 >ten.log
  ./front ten.dat "$threads" 1 >ten-high.log
  ./cov 10 0 18 "$threads" 1 >ten-low.log
  ./extend 7 15 18 all >11-all.log
  ./extend 9 18 18 all >13-18.log
  ./direct 8 3 17 0 >11common.log
  ./direct 8 4 18 0 >12-all.log
  ./direct 7 4 18 1 >11-edges.log
  ./front direct-11-3-17-0.dat "$threads" 1 common >common.log
  ./front 13-18-18-all.dat "$threads" 1 >low13.log
  ./front 11-15-18-all.dat "$threads" 1 >low11.log
  ./front direct-12-4-18-0.dat "$threads" 1 >low12.log
  ./front direct-11-4-18-1.dat "$threads" 1 >low11-edges.log
  for n in 11 12 13; do
    r=$((n-4))
    ./extend "$r" 19 19 minimum >"$n-19-cases.log"
    ./front "$n-19-19-minimum.dat" "$threads" 1 >"main-$n.log"
    ./extend "$r" 19 19 rest >"$r-rest.log"
    ./front "$n-19-19-rest.dat" "$threads" 1 >"extra-$n.log"
  done
  "$python" -B "$here/finite/totals.py" "$out"
fi
echo "Completed $mode. Logs retained in $out"

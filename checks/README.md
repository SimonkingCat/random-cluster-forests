# Reproducing the calculations

[Paper](../paper/forests.pdf) · [Recorded output](results.txt) · [Overview](../README.md)

The examples below generate their inputs locally. The new finite proofs also use the rational certificate file included in this repository. Run the commands from the repository root with assertions enabled.

## Sections 1–6 · Python checks

The first two scripts use only the standard library. They were run with CPython 3.9.6. The third used CPython 3.12.11 and NetworkX 3.5. A single Python 3.12 environment can also run all three.

```sh
python3 checks/partition.py
python3 checks/path_limit.py
python3 checks/three_point.py
```

If NetworkX is unavailable, create a separate environment for the third command.

```sh
venv=$(mktemp -d)
python3.12 -m venv "$venv"
"$venv/bin/python" -m pip install networkx==3.5
"$venv/bin/python" checks/three_point.py
```

| File | Comparison | Recorded scope |
|---|---|---|
| [partition.py](partition.py) | Direct summation over open edges versus the ordered construction, including the full distribution of vertex partitions | 69 weighted inputs, 1,566 orders across them, 5,332 conditional factorizations |
| [path_limit.py](path_limit.py) | Enumerate quotient forests and group them by the observed path. Independently enumerate possible paths and compute their weights by contraction. | 67 inputs, 1,096 quotients, 2,220 transitions |
| [three_point.py](three_point.py) | Enumerate weighted acyclic edge sets. Compare zero slack in Theorem B with the result of removing each candidate separator. | 718 weighted inputs, 20,212 triples, 7,002 equalities |

The first script evaluates the marked coefficients both by the connected-set formula (4) and by triangular inversion. It checks the transition sums, the overlap identities and the conditional factorization in Corollary 4. All 24 vertex orders are used on each of the 64 labelled four-vertex graphs. For each of the five larger examples, six orders are selected using `random.Random(47 + n)`, where `n` is the number of vertices. The sums for each selected order are exhaustive.

The second script checks (16) as an identity of integer masses, including the singleton outcome. It uses all vertex subsets of the 64 four-vertex graphs and three additional graphs, one with parallel edges.

The third script takes one graph per connected isomorphism class on three to six vertices and the connected seven-vertex classes with at most nine edges from the NetworkX graph atlas. It applies two weight rules per graph. For graphs with up to five vertices it also tests (18) at explicitly specified real fields. The derivative and edge checks are additional finite tests. The paper gives the general arguments.

## Exact computations in the four-point proofs

The version 2 computations need a C++17 compiler with GCC or Clang built-ins, a POSIX shell, and Python 3.9 or newer with its standard library. They were run with Apple Clang 21.0.0 on arm64 macOS and CPython 3.9.6. Keep assertions enabled. No numerical optimizer, remote graph database or external certificate download is needed. The checks reconstruct the graphs and integer matrices and verify the supplied rational certificates.

Run one of the following commands from the repository root. The last command includes all the preceding four-point checks. Each invocation uses a new directory under TMPDIR and prints its location. Allow several GiB of free space and time for exhaustive enumeration, particularly for the ten-vertex atlas and the eleven-vertex supports. The output directory is retained. PYTHON and CXX may specify absolute executable paths. THREADS controls the finite-graph transfer, with a default of eight. The atlas and chain sieve use five workers to fix output order.

    ./checks/run.sh chain
    ./checks/run.sh forest
    ./checks/run.sh small
    ./checks/run.sh finite
    ./checks/run.sh all

The [driver](run.sh) lists all compilation and execution steps. [Recorded outputs](verification-v2.txt) include counts and hashes, with interpreter paths and elapsed times omitted. The counts are tests of weighted polynomials or matrices. A graph or a placement may occur in more than one calculation.

### Section 7 · Chains

[atlas.cpp](atlas.cpp) builds the simple graph lists. For zero-based vertices i > j, the bit for the edge is i(i−1)/2 + j. Every accepted extension is relabelled and the codes are deduplicated. The atlas is shared by the three calculations.

[The partition sieve](chain/sieve.cpp) combines colourings with the same pair of partitions. Its two lines for each order represent the lower and upper bounds. The failed column counts exceptions to the first sufficient test. [Direct enumeration](chain/generate.cpp) reconstructs all exceptional polynomials and their deletion and contraction neighbours. [The interval checker](chain/verify.py) verifies the two reuse bounds and the interval certificates. It also checks the separate ordinary covariance calculation for the 12 lower exceptions. The two hashes refer to exceptions.txt and pairs.txt. The small mode runs both the chain and forest calculations.

### Section 8 · Ordinary covariance and a boundary law

[The ten-vertex direct count](finite/cov.cpp) handles supports through 18 edges. [filter.cpp](finite/filter.cpp) and [ten.cpp](finite/ten.cpp) generate the higher-edge supports. [possible.hpp](finite/possible.hpp) implements the constraints forcing common signs. [extend.cpp](finite/extend.cpp) and [direct.cpp](finite/direct.cpp) add independent or arbitrary marks above order ten. The two 19-edge batches called minimum and rest must be combined. The former has connected unmarked interior and at least three unmarked vertices of degree at least four. The latter includes all remaining candidates with at least two such vertices. The union requires neither connectivity of the interior nor a third vertex of high degree.

[The frontier calculation](finite/front.cpp) counts monochromatic cycle closures, which differ from the component exponent by a common shift. It uses an empty fourth slot for three marks. Every call in the driver uses stride one. [totals.py](finite/totals.py) checks the atlas counts, batch sizes, ordered colouring multiplicities, number of query tests and zero failed tests. Rows split into minimum and rest are added in the paper. Across these batches the number of query tests is 229,968,084.

[boundary.py](boundary.py) independently generates the 52 entries of the five-terminal table, checks nonnegativity after translating the parameter by 3000, then projects out one mark. It uses exact integers and can be run on its own.

### Section 9 · Cycle gains

[list.py](forest/list.py) enumerates supports after common-forest contraction. [form.cpp](forest/form.cpp) constructs coefficient matrices and the matrices for exchanging a pair of edges. [report.py](forest/report.py) identifies the 189 rows that require compensation. [direct.cpp](forest/direct.cpp) reconstructs cycles independently and compares every matrix entry. [audit.py](forest/audit.py) independently enumerates the input set, bounds reuse, and uses integer arithmetic to verify the norm and positive semidefiniteness conditions with [the rational certificates](forest/certificates.txt). The three hashes cover multi.txt, nb.txt and certificates.txt respectively. [test.py](forest/test.py) provides separate small examples for the parallel and path identities using rational arithmetic and seed 481035. These examples are consistency checks.

## Lean

[ThreePoint.lean](ThreePoint.lean) contains eleven algebraic lemmas. They include the quadratic and its homogenization, the product rule and zero propagation in Lemma 7, and identities for the triangle example and the forced merge in Corollary 4. The file also checks two auxiliary polynomial identities, `slack` and `discriminant`. Its scope excludes the combinatorial, analytic and probabilistic parts of the proofs.

[Cycles48.lean](Cycles48.lean) checks 13 algebraic statements for the two-colour inequalities. [Compass48.lean](Compass48.lean) checks 11 for the cycle-gain and parallel identities. Together with the original eleven these give 35 declarations. The finite enumerations are separate from these proofs.

The recorded run used Lean 4.33.1 and [mathlib at 0df444a](https://github.com/leanprover-community/mathlib4/tree/0df444a360eaa60ab8c11dca51a86af692955474). In an existing Lake project with that dependency, run `lake env lean -s65536` followed by the absolute path to `checks/ThreePoint.lean`. For a separate checkout with Elan and Git installed, start at the repository root.

```sh
proofdir="$PWD/checks"
work=$(mktemp -d)
git clone --filter=blob:none --no-checkout https://github.com/leanprover-community/mathlib4.git "$work/mathlib4"
cd "$work/mathlib4"
git checkout --detach 0df444a360eaa60ab8c11dca51a86af692955474
lake exe cache get
for name in ThreePoint Cycles48 Compass48; do
    lake env lean -s65536 "$proofdir/$name.lean" || exit 1
done
```

Each declaration has a `#print axioms` line. The recorded run reports only `propext`, `Classical.choice` and `Quot.sound`.

## Typesetting

Run `./build.sh` from the repository root with pdfLaTeX and BibTeX available. The checked-in PDF was built with TeX Live 2026, pdfTeX 1.40.29 and the packages listed in [forests.tex](../paper/forests.tex). The build copies only the source and bibliography into a new directory and regenerates the bibliography. The build and checks were run on macOS, arm64.

# Reproducing the calculations

[Paper](../paper/forests.pdf) · [Recorded output](results.txt) · [Overview](../README.md)

The scripts contain their input graphs and weight rules. They use exact integers or rational numbers. No external data files are needed. Run the commands from the repository root with assertions enabled.

## Python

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

## Lean

[ThreePoint.lean](ThreePoint.lean) contains eleven algebraic lemmas. They include the quadratic and its homogenization, the product rule and zero propagation in Lemma 7, and identities for the triangle example and the forced merge in Corollary 4. The file also checks two auxiliary polynomial identities, `slack` and `discriminant`. Its scope excludes the combinatorial, analytic and probabilistic parts of the proofs.

The recorded run used Lean 4.33.1 and [mathlib at 0df444a](https://github.com/leanprover-community/mathlib4/tree/0df444a360eaa60ab8c11dca51a86af692955474). In an existing Lake project with that dependency, run `lake env lean -s65536` followed by the absolute path to `checks/ThreePoint.lean`. For a separate checkout with Elan and Git installed, start at the repository root.

```sh
proof="$PWD/checks/ThreePoint.lean"
work=$(mktemp -d)
git clone --filter=blob:none --no-checkout https://github.com/leanprover-community/mathlib4.git "$work/mathlib4"
cd "$work/mathlib4"
git checkout --detach 0df444a360eaa60ab8c11dca51a86af692955474
lake exe cache get
lake env lean -s65536 "$proof"
```

Each declaration has a `#print axioms` line. The recorded run reports only `propext`, `Classical.choice` and `Quot.sound`.

## Typesetting

Run `./build.sh` from the repository root with pdfLaTeX and BibTeX available. The checked-in PDF was built with TeX Live 2026, pdfTeX 1.40.29 and the packages listed in [forests.tex](../paper/forests.tex). The build copies only the source and bibliography into a new directory and regenerates the bibliography. The build and checks were run on macOS, arm64.

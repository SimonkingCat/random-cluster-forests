# Where the argument stops

[Both papers](README.md) · [中文入口](README.zh-CN.md) · [The table](#the-table-to-test) · [The Lean reduction](#the-r3-reduction) · [Verification](#verification)

The target is a sign for **every finite graph**. With four distinct sites, let $X$ and $Y$ denote connection of pairs 01 and 23. If $Z_{ij}$ is the unnormalized mass of $X=i,Y=j$, the sign is that of $Z_{11}Z_{00}-Z_{10}Z_{01}$. A proposed graph counterexample needs specified edges, positive activities, $0<q<1$ and a verified negative determinant.

## The table to test

Start with [Four-terminal, Theorem C](four-terminal/paper/statements.tex) and its [proof](four-terminal/paper/powers.tex). The abstract table $w^*$ is called `V` in [the code](four-terminal/checks/powers.py) and [recorded output](four-terminal/checks/expected/powers.log). At $q=1/2$ its four cells are

| | 23 disconnected | 23 connected |
| --- | ---: | ---: |
| **01 disconnected** | 48 | 119 |
| **01 connected** | 119 | 211 |

The covariance is $(211\cdot48 - 119^2)/497^2 = -4033/247009$. Every parallel power passes the 1,387 specified tests, and from the second copy on the covariance is positive. Section 4 proves the assertion for all powers. Adding more identical copies and reading the same test outcomes cannot exclude `V`.

**Two useful next steps.** Find an inequality necessary for graph tables that `V` violates, or construct graphs approaching its normalized table at this $q$. The first outcome would exclude one candidate, leaving the wider sign question open. The second would imply actual negative graphs by continuity. Realizability is unknown.

## When two networks are joined

[Theorems A and B](four-terminal/paper/coefficients.tex) concern two disjoint four-terminal networks joined to four query vertices by eight edges.

| Assumption | What follows |
| --- | --- |
| Every pair of terminals on each side has a direct edge of activity at least $2/3$ | All gate coefficients are nonnegative. There is no size bound on either interior. |
| Each side separately has nonnegative covariance for its designated pairs | The proof covers 207 of 351 nontrivial symmetry classes. It gives no sign for the remaining 144. |

`V` fails the second premise. It cannot be used as a counterexample to Theorem B. Even covering every class would still require a way to handle graphs without this decomposition. The [forest paper](paper/) gives separate results for bounded graphs, chains and the forest limit.

## The R3 reduction

This is a separate route in [Open Math Agents](https://github.com/lefttosolve2/open-math-agents/tree/80610a0bdc3479f2a5aed5e0c83dbae97e969558). A reduction proves an implication. All its hypotheses are needed along that route.

| Step | Merged work |
| --- | --- |
| R3 | SimonkingCat reduced the target to three hypotheses involving cubic bipartite graphs. [#352741](https://github.com/lefttosolve2/open-math-agents/pull/352741) |
| H1 and H2 | GusEllerm proved the even-path construction and degree completion. [#354515](https://github.com/lefttosolve2/open-math-agents/pull/354515) · [#354846](https://github.com/lefttosolve2/open-math-agents/pull/354846) |
| H3 | Magicalliuning split off a mirror identity, then distinguished short pivotal supports. [#399736](https://github.com/lefttosolve2/open-math-agents/pull/399736) · [#402422](https://github.com/lefttosolve2/open-math-agents/pull/402422) · [#409089](https://github.com/lefttosolve2/open-math-agents/pull/409089) · [#410605](https://github.com/lefttosolve2/open-math-agents/pull/410605) |

At the linked snapshot of 2 January 2027 (UTC+8), the next statement to inspect is [the uniform growth condition without short pivotal support](https://github.com/lefttosolve2/open-math-agents/blob/80610a0bdc3479f2a5aed5e0c83dbae97e969558/reductions/random-cluster-connectivity-positive-correlation.R3.H3.R1.H2.R1.lean#L33). No direct proof file for `R3.H3.R1.H2.R1.H2` was found there. The girth threshold and the common activity must be chosen before the base graph and markings. Check the upstream branch again before resuming.

## Verification

Run commands from the repository root. Use the paper-specific instructions for dependencies.

| Purpose | Command or evidence |
| --- | --- |
| Offline check with Python 3.9+ | `python3 quickcheck.py` checks both 40-file lists, two forest test suites and the one-copy determinant above. |
| [Four-terminal checks](four-terminal/checks/README.md) | `bash four-terminal/checks/replay.sh` compares eight outputs using Python, NumPy, SymPy and a C++17 compiler. |
| [Forest checks](checks/README.md) | See [recorded results](checks/verification-v2.txt) before running `./checks/run.sh all` for Sections 7–9. Sections 1–6 and Lean have separate instructions. |
| Rebuild a PDF | Forests · `./build.sh`. Four-terminal · `bash four-terminal/build.sh`. Both build in new directories. |

Lean checks 35 auxiliary statements for forests and 17 for the four-terminal paper. Neither checks all graph arguments or certificate programs.

**Fixed editions** · [Forests v2](https://github.com/SimonkingCat/random-cluster-forests/tree/54e715d40f378930704a42c6c9711a50398094ce) · [Four-terminal v1](https://github.com/SimonkingCat/random-cluster-forests/tree/8177fc2e01ac939f58c17380ea5cb23866c05e32/four-terminal). The [forest manifest](checks/forests-v2.sha256) covers the original `paper` and `checks` files, build script and citation. The [four-terminal manifest](four-terminal/SHA256SUMS) covers its standalone package.

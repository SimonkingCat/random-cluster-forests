# Forest representations and four-point inequalities for random-cluster connectivity below one

**Junbo Niu** · v2 · 20 December 2026 · Preprint, not peer reviewed

[PDF · 23 pages](forests.pdf) · [Citation](../CITATION.cff) · [Source](forests.tex) · [References](references.bib) · [Both papers](../README.md)

## Where each result applies

| Theorem | Hypotheses | Result and source |
| --- | --- | --- |
| A | Any finite graph, $0<q<1$ | [Sections 2–5](forests.tex) sample the connectivity partition by thinning a forest of connected groups. This separates two contributions to the covariance. |
| B | Weighted unrooted forests | [Section 6](forests.tex) proves $T^2\le p_{ab}p_{bc}p_{ca}$ for the probability $T$ that all three sites connect. Equality is characterized by a separator when all three are in one component. |
| C | Any chain of graphs with at most nine vertices per graph, glued only along successive designated pairs | [Section 7](connectivity.tex) gives lower and upper bounds for the two outer pairs at every $0<q<1$. |
| D | At most ten vertices **or** at most nineteen edges | [Section 8](connectivity.tex) proves nonnegative covariance for all positive edge activities and $0<q<1$. |
| E | Weighted unrooted forests, each component off the four marks of order at most six | [Section 9](gains.tex) proves the same lower bound as C for arbitrarily many components. |

**Which model?** The forest law is the limit $v_e=q w_e$ as $q$ tends to zero. Each spanning forest has weight equal to the product of its edge weights. Theorems B and E concern that limit. Theorem A represents the partition at positive $q$.

**Which bounds?** Let $C$ be the covariance, $U$ the probability of at least one queried connection and $j_+,j_-$ the probabilities of the two exact cross-pairings. Write $j=j_++j_-$. Both C and E give $C\ge Uj+4j_+j_-$. Theorem C also gives $(1-q)(C+Uj)\le 2j(1-j)+4j_+j_-$. Both allow replacing individual edges by two-terminal networks with private interiors.

Section 8.3 excludes a family of five-terminal tables for all real $N\ge3000$. Section 9 also gives a two-dimensional determinant bound through eight vertices and a one-dimensional variance bound through nine.

## Evidence and versions

A and B have analytic proofs. C–E use exact finite computations. See the [reproduction guide](../checks/README.md), [small examples](../checks/results.txt) and [v2 enumeration output](../checks/verification-v2.txt). Lean covers 35 algebraic statements. The graph reductions and enumerations are outside those checks. The [bibliography](references.bib) includes work by Liu, Magicalliuning, Kuprel and Schubr.

[Version 1](https://github.com/SimonkingCat/random-cluster-forests/blob/1015377b3fbf44ba5b7eb122e70542160a562e1c/paper/forests.pdf) introduced A and B. [Version 2](https://github.com/SimonkingCat/random-cluster-forests/tree/54e715d40f378930704a42c6c9711a50398094ce) adds the four-point results. For a different construction with two arbitrary interiors, see the [four-terminal paper](../four-terminal/).

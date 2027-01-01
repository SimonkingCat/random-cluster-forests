# Forest representations and four-point inequalities for random-cluster connectivity below one

> **Companion preprint · 2 January 2027**
>
> [Four-terminal inequalities for random-cluster connectivity below one](four-terminal/paper/boundary.pdf) · [Guide in Chinese](four-terminal/paper/guide-cn.pdf) · [Proof certificates and citation](four-terminal/)
>
> This separate paper treats two networks with arbitrary interiors under sufficient conditions and gives a limitation of parallel composition. It does not settle the general conjecture.

**Junbo Niu** · Version 2 · 20 December 2026 · Research preprint, not peer reviewed

[Read the paper (PDF, 23 pages)](paper/forests.pdf) · [中文导读](README.zh-CN.md) · [Reproduce the calculations](checks/README.md) · [Bibliography](paper/references.bib)

If we learn that vertices $a,b$ are connected, does this make it at least as likely that $c,d$ are connected? For the free random-cluster law with positive edge activities and $0<q<1$, this is [Conjecture 6.3 of Çiçeksiz and Ravichandran](https://arxiv.org/pdf/2610.00549#page=35). **The unrestricted conjecture remains open.**

## Results

Let $C$ be the covariance of the two connection indicators, $U$ the probability that at least one connection occurs, and $j_+,j_-$ the probabilities of exactly the partitions $ac\mid bd$ and $ad\mid bc$ on the marks. Put $j=j_++j_-$. The two cross-pairings describe ways in which both queries fail.

| Result | Domain | Conclusion |
|---|---|---|
| Theorem A, Sections 2–5 | All finite graphs, $0<q<1$ | An ordered construction samples the vertex partition by thinning a forest of connected groups. The conditional and remaining covariance terms are explicit. |
| Theorem B, Section 6 | Weighted unrooted forests | $T^2\le p_{ab}p_{bc}p_{ca}$ for the three-way connection probability $T$, with a separator characterization of equality. |
| Theorem C, Section 7 | $0<q<1$, any number of networks of order at most nine joined in a chain along designated pairs | For the two outer pairs, $C\ge Uj+4j_+j_-$ and $(1-q)(C+Uj)\le 2j(1-j)+4j_+j_-$. |
| Theorem D, Section 8 | $0<q<1$, at most ten vertices **or** at most nineteen edges | $C\ge0$ for arbitrary positive activities and any two queried pairs. |
| Theorem E, Section 9 | Weighted unrooted forests, each component off the four marks of order at most six | $C\ge Uj+4j_+j_-$ for arbitrarily many components. |

Sections 7 and 9 also allow replacing individual edges by two-terminal networks with private interiors. In Section 8.3 an avoidance inequality excludes a family of proposed five-terminal laws for all real $N\ge3000$. Section 9 proves a determinant inequality for arbitrary two-dimensional edge gains through eight vertices and a one-dimensional variance bound through nine.

The forest law is obtained by setting $v_e=q w_e$ and letting $q$ decrease to zero. All spanning forests, with any number of trees and no distinguished roots, have weights proportional to the product of the $w_e$ on their edges. Results specific to this limit do not establish the positive-$q$ conjecture.

## Versions and verification

[Version 1](https://github.com/SimonkingCat/random-cluster-forests/blob/1015377b3fbf44ba5b7eb122e70542160a562e1c/paper/forests.pdf) introduced the ordered construction and three-point theorem. Version 2 retains those results and adds the four-point sections, the exact finite checks, and the compensation certificates. The paper discusses the related work of Liu, Magicalliuning, Kuprel, Schubr and others.

Theorems A and B have analytic proofs. Theorems C–E use exhaustive finite calculations. The three Lean files check 35 algebraic statements. The graph reductions and exhaustive computations are outside the Lean verification. See [the check guide](checks/README.md) and [the recorded output](checks/verification-v2.txt).

The main [LaTeX source](paper/forests.tex) includes [Sections 7–8](paper/connectivity.tex) and [Section 9](paper/gains.tex). Run `./build.sh` with pdfLaTeX and BibTeX from the repository root to rebuild in a new directory. The script leaves the checked-in PDF unchanged.

Junbo Niu directed the investigation and chose the research problem. OpenAI Codex and its research agents developed mathematical arguments, wrote and ran verification code, and drafted and revised the manuscript.

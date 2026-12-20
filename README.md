# An ordered forest representation for random-cluster partitions and a sharp three-point inequality

**Junbo Niu** · 20 December 2026 · Research preprint, not peer reviewed

[Read the paper (PDF, 10 pages)](paper/forests.pdf) · [中文导读](README.zh-CN.md) · [LaTeX](paper/forests.tex) · [References](paper/references.bib) · [Reproduce the checks](checks/README.md)

For four distinct vertices of a finite graph, does learning that $a$ connects to $b$ make it at least as likely that $c$ connects to $d$? This is [Conjecture 6.3 of Çiçeksiz and Ravichandran](https://arxiv.org/pdf/2610.00549#page=35) for the random-cluster model with $0<q<1$. **This paper gives a decomposition of that covariance. The general conjecture remains unresolved by the argument.**

## Two results

**Theorem A · Sampling the partition.** Choose a vertex order. At each step, form a connected group and give it at most one earlier group as a parent. Retain each parent edge independently with probability $1-q$. With the transition in equation (9), the resulting groups merge into exactly the random-cluster partition in law. This recovers which vertices are connected. It makes no claim about the law of the original open edges.

Given the groups and parents, two connections can help each other by sharing forest edges. Equation (12) gives the size of this nonnegative contribution. Averaging over the random groups and parents introduces another covariance. In the alternative decomposition (15), the missing bound is $\operatorname{Cov}(x(S),f(S))\geq -pj$.

**Theorem B · Three points in an unrooted forest.** With activities $v_e=q w_e$ and $q$ tending to zero, the sampler becomes a path exploration of a forest with weight $\prod_{e\in F} w_e$ (Proposition 5). Write $T$ for the probability that three distinct vertices lie in the same tree and $p_{ij}$ for a pair's connection probability. Then

$$
T^2 \leq p_{ab} p_{bc} p_{ca}.
$$

For three marks in one component of the underlying graph, equality holds exactly when some vertex lies on every path between any two marks. The vertex can itself be a mark. If the marks span several components, both sides vanish. The constant one is sharp. A triangle on page 10 shows why this bound does not extend to all positive $q$.

## Proofs and checks

The construction uses the marked expansion in [Lijia Liu's report](https://zenodo.org/records/25419275). Its stable polynomial also supplies the quadratic used for the three-point bound. For the equality case, Section 6 varies the matching operator coefficients while keeping the Laplacian fixed.

The [code and recorded results](checks/README.md) cover 1,566 full partition laws, 2,220 limiting transitions and 20,212 triples. Eleven Lean lemmas check algebraic steps. The general probabilistic and graph-theoretic proofs are in the manuscript.

To rebuild the paper with pdfLaTeX and BibTeX, run `./build.sh` from this directory. The script prints the path to a fresh PDF. It leaves the checked-in copy unchanged.

Junbo Niu directed the investigation and chose the research problem. OpenAI Codex and its research agents developed mathematical arguments, wrote and ran verification code, and drafted and revised the manuscript. See Section 7 for scope and contributions.

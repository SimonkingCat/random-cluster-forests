# Random-cluster connectivity below one

[中文](README.zh-CN.md) · [One-page visual guide in Chinese](four-terminal/paper/guide-cn.pdf) · [Open questions and proof map](RESEARCH.md)

If one pair of vertices is connected, can a second, disjoint pair become **less** likely to be connected? We study [Conjecture 6.3](https://arxiv.org/pdf/2610.00549v1#page=35) for finite graphs with positive edge activities and $0<q<1$. **Neither paper settles the general case.**

## Two preprints by Junbo Niu

| Paper | What to look for | Supporting material |
| --- | --- | --- |
| [Four-terminal inequalities](four-terminal/paper/boundary.pdf) · v1 · 13 pages · Jan 2027 | Two networks of arbitrary size under a terminal-edge condition. An abstract table shows why testing parallel copies can miss a negative sign. | [Theorems A–C](four-terminal/) · [Checks](four-terminal/checks/) · [Cite](four-terminal/CITATION.cff) |
| [Forest representations and four-point inequalities](paper/forests.pdf) · v2 · 23 pages · Dec 2026 | An ordered forest construction, chains of small networks and a proof for graphs with at most 10 vertices **or** at most 19 edges. | [Theorems A–E](paper/) · [Checks](checks/) · [Cite](CITATION.cff) |

Each paper starts its own theorem lettering. The repository citation is for the forest paper. Use the first row's citation for the four-terminal paper.

## Run a small check

Run this from the repository root with Python 3.9 or newer. Only the standard library is needed.

```sh
python3 quickcheck.py
```

This checks the two releases and runs small examples offline. [Full verification and source files](RESEARCH.md#verification) are separate. The full forest enumeration needs several GiB of disk space.

Both manuscripts are unrefereed. Junbo Niu chose the problem and directed the research. OpenAI Codex and its agents contributed mathematical arguments, code, verification and writing. The Lean checks in this repository cover selected statements only.

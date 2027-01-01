# Four-terminal inequalities for random-cluster connectivity below one

Junbo Niu · 2 January 2027 · Preprint v1 · Not peer reviewed

[English manuscript, 13 pages](paper/boundary.pdf) · [中文导读，一页](paper/guide-cn.pdf) · [LaTeX master](paper/boundary.tex) · [Verification guide](checks/README.md) · [Source notes](SOURCES.md)

This self-contained companion to the [earlier paper on weighted forests](https://github.com/SimonkingCat/random-cluster-forests/tree/54e715d40f378930704a42c6c9711a50398094ce) studies [Conjecture 6.3 of Çiçeksiz and Ravichandran](https://arxiv.org/pdf/2610.00549v1#page=35). It does not prove the conjecture for general graphs. OpenAI Codex assisted in derivation, computation, checking and writing, as disclosed in the manuscript.

| Result | Input | Conclusion |
|---|---|---|
| Theorem A, pp. 1, 6–7 | Two disjoint four-terminal graphs joined through four query vertices, with all six terminal activities in each graph at least 2/3 | All coefficients of the covariance numerator in the eight joining activities are nonnegative. The interiors are unrestricted. Equation (15) gives an alternative test on their tables. |
| Theorem B, pp. 2, 8–10 | Both interior graphs satisfy the queried inequality separately | A certified set of 207 of the 351 nontrivial gate orbits. The proof gives no conclusion for the other 144. |
| Theorem C, pp. 2–3, 10–12 | An abstract positive partition table at q = 1/2 | The first covariance is negative. Every higher parallel power has positive covariance and all positive powers pass the stated 1,387 tests. Graph realizability is unknown. |

The number of gate orbits is specific to this geometry. The 1,387 rows include 1,375 graph constraints and 12 additional comparisons. None is a substitute for a characterization of graph tables.

## Citation

Junbo Niu (2027). *Four-terminal inequalities for random-cluster connectivity below one*. Preprint, version 1, 2 January 2027. [Citation file for this paper](CITATION.cff).

The repository-level citation refers to the earlier forest paper. Use the citation above for the results in this directory.

## Rebuilding and checking

Start in the `four-terminal` directory of a fresh checkout. Run `shasum -a 256 -c SHA256SUMS` from this directory to check the included files. With TeX Live, latexmk, pdfLaTeX and standard LaTeX packages on the search path, `bash build.sh` creates the English article in a fresh build directory. The references are in the source. The Chinese guide is optional. Use `bash build.sh both` with XeLaTeX, xeCJK, Songti SC and Times New Roman available. The two PDFs supplied here can be read without installing a toolchain.

Run `bash checks/replay.sh` with the prerequisites in the [verification guide](checks/README.md). No network requests or optimization solver are required. The Lean files are optional auxiliary checks. Neither the graph arguments nor the certificate verifiers are fully formalized.

## 中文阅读顺序

先读[中文导读](paper/guide-cn.pdf)。英文第 1–2 页列出三个定理。第 7 页给出两个内部网络都可以任意大时的一种充分条件。第 8 页式 (20) 展示合并前后的概率怎样共同抵消负项。第 10–12 页证明，增加同名接点的并联份数仍不足以从这些检查推出单份符号。

后续最有判别力的问题是能否用真实图特有的额外约束排除定理 C 的 15 格表，或者构造负号可以独立核算的真实图。本稿为独立预印本第一版，未经同行评审。

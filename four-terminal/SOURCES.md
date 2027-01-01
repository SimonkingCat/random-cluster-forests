# Source and verification notes

This record documents the sources and checks for version 1 of the four-terminal preprint by Junbo Niu. The earlier forest manuscript is unchanged. We make no claim about priority or the latest public status of the conjecture.

## Sources used in the article

- **[1] Altes and Altes.** The [archived working paper](https://github.com/SteveAltes/random-cluster-chains/blob/d3daaed8dbe84ec8adc947bfa3af942eca002fc2/paper.md) states the result for a tree of vertex pairs. Its header attributes research direction to Steve and Remy Altes and mathematics, code and writing to Perplexity Computer. Checked against the pinned text.
- **[2] Çiçeksiz and Ravichandran.** The [arXiv record](https://arxiv.org/abs/2610.00549v1) and [Conjecture 6.3 on p. 35](https://arxiv.org/pdf/2610.00549#page=35) were checked. The target uses four distinct vertices with positive edge activities.
- **[3] Kuprel.** The attribution refers to the archived Left to Solve discussion [note 2910136](https://lefttosolve.com/api/desk/board?problem=random-cluster-connectivity-positive-correlation&since=2910135) of 20 December 2026 UTC. Checked against the project's saved board response and author handle. This endpoint may change and is not a refereed source. No claim is made about the person behind the handle.
- **[4] Liu.** [Zenodo record 25419275](https://doi.org/10.5281/zenodo.25419275) was checked from the project's archived metadata and full report. The live record could not be retrieved in this preparation. The file matches the metadata checksum `md5:4cff87182af5616b7228e13fa36fbafc`. The record title covers several reports. The relevant internal sections have headings on three neighbors and on separate components and marked expansions. The graph proofs needed for this article are included in Section 2.
- **[5] Niu.** The [archived version 2](https://github.com/SimonkingCat/random-cluster-forests/tree/54e715d40f378930704a42c6c9711a50398094ce) was checked against the pinned repository and local copy. The 43-page local version 4, dated 21 December 2026, was consulted for the marked comparison. Its later sections are not attributed to the public version 2.
- **[6] OpenAI.** The [pinned source for the site pressure](https://github.com/openai/math/blob/fd4aeeb2ee4fc729c18d98444fed42fd0529eeeb/preprints/Self-dual-random-cluster-interfaces-below-one-September-23-2026/build/sections/01-pressure.tex#L32-L77) was checked at commit `fd4aeeb2ee4fc729c18d98444fed42fd0529eeeb`. The present proof supplies the marked comparison and the table tests explicitly.

## Scope of verification

The mathematical material comes from the author's local work on marked components and four-terminal composition. The two latest research archives were checked against their stored lists of 31 and 26 file hashes. The verification programs were adapted to run here with package-relative imports. The visible-subgraph proof in Section 2.2 uses a shorter coefficient argument. The independent four-vertex test was added for this paper.

The programs reproduce the sign certificates with exact arithmetic. The initial discoveries used exploratory calculations. The paper neither infers nonexistence from a numerical search nor treats finitely many parallel orders as all orders. A human author review and independent mathematical review remain outstanding. No external AI theorem is invoked to infer the graph sign from a tensor prediction score.

The English article and the Chinese guide were built with TeX Live 2026 using pdfLaTeX and XeLaTeX respectively. Each page was rendered and visually checked. Neither file was assessed against a publisher's production rules. Rebuilding the guide can change the PDF identifier even when the rendered page is identical.

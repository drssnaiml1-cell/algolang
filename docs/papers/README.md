# Research papers on AlgoLang

## AlgoLang: A Language Without Functions and Its Exact Safety Checks for AI Agent Programs

**[Read the paper (PDF, 11 pages)](Sanakkayala_2026_AlgoLang_Exact_Safety_Checks_IJCMI_18-1.pdf)**

S. Sanakkayala, "AlgoLang: A Language Without Functions and Its Exact Safety Checks for AI Agent Programs", *International Journal of Computational Mathematical Ideas*, vol. 18, no. 1, pp. 202600180134–202600180144, December 2026 (published 15 December 2026). ISSN 0974-8652. Article page: [https://www.ijcmi.com/index.php/journal/article/view/55](https://www.ijcmi.com/index.php/journal/article/view/55)

**Published version:** [IJCMI article page](https://www.ijcmi.com/index.php/journal/article/view/55) · [Journal PDF](https://www.ijcmi.com/index.php/journal/article/view/55/51) · Keywords: AlgoLang, AI agents, programming languages, static analysis, decidability, information flow, human oversight, AI governance, uncertainty, counterexamples. The published article is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); the AlgoLang code stays under Apache 2.0.

The paper shows that a language with only agents and flows, and no functions, loops or recursion, allows exact answers to safety questions that are undecidable in ordinary languages. It studies AlgoLang 1.5.0 (commit `44a9fad`).

The paper also reports gaps in AlgoLang 1.5.0, such as a confidence check written with `or` instead of `and` being accepted by the compiler, and proposes fixes. The AlgoLang Verifier and the holding gate it describes are supplied with the paper and are **not part of this repository or of the 1.5.0 release**.

The author designed AlgoLang and is Editor-in-Chief of the journal; the paper declares both.

### BibTeX

```bibtex
@article{sanakkayala2026algolang,
  author  = {Sanakkayala, Satyanarayana},
  title   = {{AlgoLang}: A Language Without Functions and Its Exact Safety Checks for {AI} Agent Programs},
  journal = {International Journal of Computational Mathematical Ideas},
  volume  = {18},
  number  = {1},
  pages   = {202600180134--202600180144},
  year    = {2026},
  month   = dec,
  issn    = {0974-8652},
  url     = {https://www.ijcmi.com/index.php/journal/article/view/55},
  note    = {Published 15 December 2026}
}
```

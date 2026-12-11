# Changelog

Fixes made in response to feedback on earlier milestones and the peer review.

| Feedback | Source | What we changed | Link |
|---|---|---|---|
| The software the report depends on is not cited | Peer review (samflynn, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7523808000)) | Added citations for scikit-learn, pandera and Quarto to `references.bib` and cited them in the report | #132 |
| The report lists the authors but no affiliations | Peer review (samflynn, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7523808000); YingzhuPan1823, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7535960382)) | Added each author's program and university to the report header | #136 |
| Unclear why feature selection stopped at four features | Peer review (YingzhuPan1823, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7535960382)) | Added a sentence explaining that four features were fixed in advance and why | #137 |
| The Discussion described a "linear effect on the response", which is imprecise for logistic regression | Peer review (YingzhuPan1823, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7535960382)) | Reworded the assumption as a linear relationship with the log-odds of CKD | #138 |
| The notebooks in `notebooks/` are not mentioned in the README | Peer review (samflynn, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7523808000)) | Added a note to the README saying the scripts are the analysis of record and the notebooks are earlier exploration | #134 |
| F2 alone can hide the trade-off, so compare with a baseline that predicts CKD for everyone | Peer review (YingzhuPan1823, [comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/18#issuecomment-7535960382)) | Added the baseline to Table 2 and discussed it in the Results | #139 |

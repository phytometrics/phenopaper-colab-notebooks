# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 653 AI-verified notebooks" /></a></p>
<!-- publication-summary:end -->

AI-verified Google Colab demonstrations for selected plant phenotyping papers. Each notebook runs a small, documented part of a paper’s workflow; it does not establish paper-wide performance or reproduce every experiment.

公開論文の解析手順を小さな例で実行できる Colab ノートブックです。

[Review status / レビュー状況](#review-status) · [Review records / レビュー記録](reviews/index.md) · [Revision history / 改訂履歴](archive/README.md)

## About PhenoPaper / PhenoPaperについて

This repository is part of [PhenoPaper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/). Browse this collection on the [public Colab notebook gallery (no account required)](https://phytometrics.github.io/phenopaper-colab-notebooks/).

このリポジトリは[PhenoPaper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/)プロジェクトの機能の一つです。ノートブック一覧は[ログイン不要のColabノートブック一覧](https://phytometrics.github.io/phenopaper-colab-notebooks/)から閲覧できます。

### What “AI-verified” means / 「AI-verified」の意味

“AI-verified” means that the notebook completed its recorded execution checks in the stated Colab runtime. It does not authenticate the paper, repository, or notebook provenance, and it does not guarantee scientific correctness or faithful reproduction of the paper.

「AI-verified」は、記載されたColabランタイムでノートブックの実行確認を行ったという意味です。論文・レポジトリ・ノートブックの出所や真正性、科学的な正確さ、原著の忠実な再現を保証するものではありません。

<!-- notebook-index:start -->
## Contents

- [Review status / レビュー状況](#review-status)
- [Notebook index](#notebook-index)
- [Failed attempts](FAILED.md)
- [Unverified and incomplete notebooks](UNVERIFIED.md)
- [Validation and limitations](#validation-and-limitations)
- [Maintainers](#maintainers)
- [Sources and rights](#sources-and-rights)

### Review status

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| 未レビュー / Not yet reviewed | 427 |
| レビュー通過 / Review passed | 0 |
| レビュー後改訂 / Revised after review | 4 |
| 要改訂 / Revision requested | 222 |
| 根拠不足 / Insufficient evidence | 0 |

Each status refers to the current public version. **Revised after review** opens the revision notes and the passed re-review.
**レビュー後改訂**から、公開版の変更内容と再レビュー結果を確認できます。

### Notebook index

No matching public review is recorded for notebooks labeled **Not yet reviewed**. **未レビュー**は、公開中の版に対応するレビュー記録がない状態です。

Browse all 653 AI-verified notebooks in the alphabetical catalog pages below.

#### Detailed catalog with previews

- [Page 1: notebooks 1–50](catalog/page-001.md)
- [Page 2: notebooks 51–100](catalog/page-002.md)
- [Page 3: notebooks 101–150](catalog/page-003.md)
- [Page 4: notebooks 151–200](catalog/page-004.md)
- [Page 5: notebooks 201–250](catalog/page-005.md)
- [Page 6: notebooks 251–300](catalog/page-006.md)
- [Page 7: notebooks 301–350](catalog/page-007.md)
- [Page 8: notebooks 351–400](catalog/page-008.md)
- [Page 9: notebooks 401–450](catalog/page-009.md)
- [Page 10: notebooks 451–500](catalog/page-010.md)
- [Page 11: notebooks 501–550](catalog/page-011.md)
- [Page 12: notebooks 551–600](catalog/page-012.md)
- [Page 13: notebooks 601–650](catalog/page-013.md)
- [Page 14: notebooks 651–653](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 653.

| Paper and run details | Preview |
| --- | --- |
| **The power of model-to-crop translation illustrated by reducing seed loss from pod shatter in oilseed rape**<br><sub><b>Journal:</b> Journal not supplied<br><b>Authors:</b> Stephenson P, Stacey N, Brüser M, Pullen N, Ilyas M, O’Neill C, Wells R, Østergaard L.</sub><br><sub>public_id: <code>p-7456dfdca5bfc8d4bb3d0fbfab5e352a</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-7456dfdca5bfc8d4bb3d0fbfab5e352a) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1101/604769) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-7456dfdca5bfc8d4bb3d0fbfab5e352a.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-7456dfdca5bfc8d4bb3d0fbfab5e352a.ipynb) ![Validated 2026-12-20](https://img.shields.io/badge/validated-2026--12--20-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Headless reproduction of the podshatteR RIT50 analysis path (exponential-decay fitting with propagated-error CIs and the Shiny app&#x27;s three views) on the author-documented example dataset; the paper&#x27;s mutant RIT datasets are not public, so published mutant values are not reproduced.</sub><br><sub><b>Review:</b> 未レビュー / Not yet reviewed</sub><br><br><sub><b>Semantic tags:</b> crop:arabidopsis, crop:rapeseed, organ:fruit, organ:seed, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-7456dfdca5bfc8d4bb3d0fbfab5e352a.ipynb"><img src="assets/previews/p-7456dfdca5bfc8d4bb3d0fbfab5e352a.png" width="400" alt="RIT50 half-life plot from the pinned podshatteR code: fitted decay curves with 95% CI ribbons and half-life markers for the example lines 10722 and 10723." /></a><br><sub>RIT50 half-life plot from the pinned podshatteR code: fitted decay curves with 95% CI ribbons and half-life markers for the example lines 10722 and 10723.</sub> |
| **instaGraminoid, a Novel Colorimetric Method to Assess Herbicide Resistance, Identifies Patterns of Cross-Resistance in Annual Ryegrass.**<br><sub><b>Journal:</b> Plant phenomics (Washington, D.C.)<br><b>Authors:</b> Paril JF, Fournier-Level AJ.</sub><br><sub>public_id: <code>p-8453fd8445cd729f128fc828a9bb9646</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-8453fd8445cd729f128fc828a9bb9646) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.34133/2019/7937156) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8453fd8445cd729f128fc828a9bb9646.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8453fd8445cd729f128fc828a9bb9646.ipynb) ![Validated 2026-12-20](https://img.shields.io/badge/validated-2026--12--20-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executed the authors&#x27; pinned ACTION=0 colorimetric extraction on 4 bundled test photographs and the ACTION=1 elastic-net logistic cross-validation on the authors&#x27; merged sample dataframe, reproducing the paper&#x27;s ~95% overall and 92%+/23-100% transferability figures; full ~4 GB photo dataset and single-metric sweeps are out of scope.</sub><br><sub><b>Review:</b> 未レビュー / Not yet reviewed</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8453fd8445cd729f128fc828a9bb9646.ipynb"><img src="assets/previews/p-8453fd8445cd729f128fc828a9bb9646.png" width="400" alt="Original bundled test photograph (left) and the authors&#x27; ACTION=0 colorimetric extraction (right) with measured area and green metrics (instaGraminoid, pinned commit ddfc2ffe)" /></a><br><sub>Original bundled test photograph (left) and the authors&#x27; ACTION=0 colorimetric extraction (right) with measured area and green metrics (instaGraminoid, pinned commit ddfc2ffe)</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

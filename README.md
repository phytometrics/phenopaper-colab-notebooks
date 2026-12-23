# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 674 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　672 / 674 (99.7%)　·　**合格合計 / Passed**　12

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 12 |
| 要改訂 / Revision requested | 660 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 674 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–674](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 674.

| Paper and run details | Preview |
| --- | --- |
| **Linking seasonal foliar traits to VSWIR-TIR spectroscopy across California ecosystems**<br><sub><b>Journal:</b> Remote Sensing of Environment<br><b>Authors:</b> Meerdink SK, Roberts DA, King JY, Roth KL, Dennison PE, Amaral CH, Hook SJ.</sub><br><sub>public_id: <code>p-34e54448ac4030a521ed8b0fb1e56dd1</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-34e54448ac4030a521ed8b0fb1e56dd1) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.rse.2016.08.003) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-34e54448ac4030a521ed8b0fb1e56dd1.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-34e54448ac4030a521ed8b0fb1e56dd1.ipynb) ![Validated 2026-12-23](https://img.shields.io/badge/validated-2026--12--23-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executed the author MATLAB example pipeline (stratified split, LOO factor selection, 1000-iteration PLSR averaging) translated to Python for water content on 284 fresh-leaf ASD spectra; single-example replicate (validation R2 0.91), not a dataset-level verification, and the paywalled paper tables were not compared.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-34e54448ac4030a521ed8b0fb1e56dd1/b838d3b80454098470680888a9a368fcb8fb5c9e9a6701323118fd64df4ffbda-cc19896929995648be3f78d8e7be53060f90a9d49cd6ceeec9715349aaabbaac.json)</sub><br><br><sub><b>Semantic tags:</b> modality:spectral, modality:spectroscopy, modality:thermal, organ:leaf, organ:root, trait:water_status</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-34e54448ac4030a521ed8b0fb1e56dd1.ipynb"><img src="assets/previews/p-34e54448ac4030a521ed8b0fb1e56dd1.png" width="400" alt="Validation scatter: observed vs predicted water content (20% validation split, 56 samples) with averaged robust regression line, 95% CI lines and 1:1 reference, from the 1000-iteration PLSR (20 factors)." /></a><br><sub>Validation scatter: observed vs predicted water content (20% validation split, 56 samples) with averaged robust regression line, 95% CI lines and 1:1 reference, from the 1000-iteration PLSR (20 factors).</sub> |
| **Quantitative morphological analysis of 2D images of complex-shaped branching biological growth forms: the example of branching thalli of liverworts.**<br><sub><b>Journal:</b> BMC research notes<br><b>Authors:</b> Konglerd P, Reeb C, Jansson F, Kaandorp JA.</sub><br><sub>public_id: <code>p-c0602b038a00f4c332cdbe4709c932e0</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-c0602b038a00f4c332cdbe4709c932e0) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1186/s13104-017-2424-0) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c0602b038a00f4c332cdbe4709c932e0.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c0602b038a00f4c332cdbe4709c932e0.ipynb) ![Validated 2026-12-22](https://img.shields.io/badge/validated-2026--12--22-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Headless verbatim-code run of the Branchometer measurement pipeline on the repository sample image; all 10 .res sections match the author-checked-in example output (counts, coordinates, pixel lengths), with documented angle deviations under 1 degree and euclidean-length deviations under 0.5 px versus the slightly earlier 2014 reference revision; statistical species-discrimination subsection is out of scope (data on request).</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-c0602b038a00f4c332cdbe4709c932e0/cc8ced9a1cfe826c2954ba7dedc41c277b0974d1ab3818ccf0f4999e4c3a0936-76be4f2e593ef2139e6279e45123d7c1a8a81a5a47a76535aa6b962339b73168.json)</sub><br><br><sub><b>Semantic tags:</b> organ:stem</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c0602b038a00f4c332cdbe4709c932e0.ipynb"><img src="assets/previews/p-c0602b038a00f4c332cdbe4709c932e0.png" width="400" alt="simplepict99-1.pbm (author sample input) with da/db/dc maximal-disc centers measured by the headless Branchometer run; notebook-created overlay." /></a><br><sub>simplepict99-1.pbm (author sample input) with da/db/dc maximal-disc centers measured by the headless Branchometer run; notebook-created overlay.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

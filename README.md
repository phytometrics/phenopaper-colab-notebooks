# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 670 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　664 / 670 (99.1%)　·　**合格合計 / Passed**　12

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 6 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 12 |
| 要改訂 / Revision requested | 652 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 670 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–670](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 670.

| Paper and run details | Preview |
| --- | --- |
| **Modeling the consequences of heterogeneity in microbial population dynamics**<br><sub><b>Journal:</b> bioRxiv<br><b>Authors:</b> Herrmann, H. · Lawless, C.</sub><br><sub>public_id: <code>p-c61e788dd22e93d8d1ccae82897f3e45</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-c61e788dd22e93d8d1ccae82897f3e45) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1101/124412) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c61e788dd22e93d8d1ccae82897f3e45.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c61e788dd22e93d8d1ccae82897f3e45.ipynb) ![Validated 2026-12-22](https://img.shields.io/badge/validated-2026--12--22-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Single-strain (HIS3) population-simulation reproduction of the author&#x27;s detstocgrowth R workflow at pinned commit be11f0ca on Colab CPU; Monte-Carlo iterations reduced (documented) and results are qualitative, not verification of the dissertation&#x27;s dataset-level figures.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> modality:microscopy, trait:growth_development</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-c61e788dd22e93d8d1ccae82897f3e45.ipynb"><img src="assets/previews/p-c61e788dd22e93d8d1ccae82897f3e45.png" width="400" alt="Simulated HIS3 population growth (log scale) over 100 Monte-Carlo runs at inoculum N=1000, colored by growth rate; break points from bcp change-point detection with segmented piecewise fits" /></a><br><sub>Simulated HIS3 population growth (log scale) over 100 Monte-Carlo runs at inoculum N=1000, colored by growth rate; break points from bcp change-point detection with segmented piecewise fits</sub> |
| **Apple Leaf Disease Detection Using Transfer Learning**<br><sub><b>Journal:</b> Annals of Data Science<br><b>Authors:</b> Ozair Ahmad Wani · Umer Zahoor · Syed Zubair Ahmad Shah · Rijwan Khan</sub><br><sub>public_id: <code>p-6c7167b20615d4d62851a77cea1d6a8b</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-6c7167b20615d4d62851a77cea1d6a8b) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1007/s40745-024-00555-y) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6c7167b20615d4d62851a77cea1d6a8b.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6c7167b20615d4d62851a77cea1d6a8b.ipynb) ![Validated 2026-12-22](https://img.shields.io/badge/validated-2026--12--22-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.18.34 · spark-local/GLM-5.3-Flash-EXL3 · variant: high · reasoning effort: high</sub><br><sub><b>Demonstration:</b> Runs the author&#x27;s pretrained GoogLeNet checkpoint (pinned commit) with the webapp.py preprocessing on the author-bundled 634-image 4-class test split, exporting per-image predictions, a confusion matrix rebuilt duplicate-safely from that table, per-class accuracies, and overall accuracy. Limitations: inference only; paper-reported metrics remain incomparable because full text was inaccessible; modern torchvision replaces pinned torch 1.11.</sub><br><sub><b>Review:</b> [改訂後に再レビュー合格 / Passed after revision](archive/p-6c7167b20615d4d62851a77cea1d6a8b/README.md#revision-150f59a86867) · v2</sub><br><br><sub><b>Semantic tags:</b> crop:apple, organ:leaf, task:object_detection, task:stress_disease</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6c7167b20615d4d62851a77cea1d6a8b.ipynb"><img src="assets/previews/p-6c7167b20615d4d62851a77cea1d6a8b.png" width="400" alt="Apple leaf samples with author class labels and predictions from the pretrained GoogLeNet checkpoint." /></a><br><sub>Apple leaf samples with author class labels and predictions from the pretrained GoogLeNet checkpoint.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

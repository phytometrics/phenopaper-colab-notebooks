# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 666 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　462 / 666 (69.4%)　·　**合格合計 / Passed**　8

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 204 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 8 |
| 要改訂 / Revision requested | 454 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 666 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–666](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 666.

| Paper and run details | Preview |
| --- | --- |
| **RAPTOR: Row and position tracheid organizer in R**<br><sub><b>Journal:</b> Dendrochronologia.<br><b>Authors:</b> Peters RL, Balanzategui D, Hurley AG, von Arx G, Prendin AL, Cuny HE, Björklund J, Frank DC, Fonti P.</sub><br><sub>public_id: <code>p-a4a043880c43a15c12bdd8e9d93cacb0</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-a4a043880c43a15c12bdd8e9d93cacb0) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.dendro.2017.10.003) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-a4a043880c43a15c12bdd8e9d93cacb0.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-a4a043880c43a15c12bdd8e9d93cacb0.ipynb) ![Validated 2026-12-21](https://img.shields.io/badge/validated-2026--12--21-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executed the authors&#x27; full RAPTOR v1.0.1 R workflow (is.raptor, graph.cells, align, first.cell, pos.det and batch.mode) on the bundled LOT_PICEA example (years 2007-2013) on a fresh Colab CPU runtime; single-sample demonstration, not a validation of the paper&#x27;s multi-species statistics.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> task:annotation_qc</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-a4a043880c43a15c12bdd8e9d93cacb0.ipynb"><img src="assets/previews/p-a4a043880c43a15c12bdd8e9d93cacb0.png" width="400" alt="pos.det row/position overlay for LOT_PICEA ring year 2010 (RAPTOR 1.0.1, author defaults): 1075 cells detected, 915 assigned to rows and positions." /></a><br><sub>pos.det row/position overlay for LOT_PICEA ring year 2010 (RAPTOR 1.0.1, author defaults): 1075 cells detected, 915 assigned to rows and positions.</sub> |
| **Quantifying cell densities and biovolumes of phytoplankton communities and functional groups using scanning flow cytometry, machine learning and unsupervised clustering**<br><sub><b>Journal:</b> Journal not supplied<br><b>Authors:</b> Thomas MK, Fontana S, Reyes M, Pomati F.</sub><br><sub>public_id: <code>p-1d43e9448655bf19951d4497935e2e98</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-1d43e9448655bf19951d4497935e2e98) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1101/274357) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-1d43e9448655bf19951d4497935e2e98.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-1d43e9448655bf19951d4497935e2e98.ipynb) ![Validated 2026-12-21](https://img.shields.io/badge/validated-2026--12--21-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Re-executes the authors&#x27; R pipeline (biovolume random forest, community density dynamics, flowPeaks functional-group clustering and cluster dynamics) on the authors&#x27; Zenodo example data, matching their shipped outputs to 1e-6 (densities) and 0.8% median relative difference (cluster biovolumes); the raw-file cleaning step is documented but not re-executed because its inputs ship only in an 8.2 GB archive, and the group random forest is trained on a documented 20k-row subsample due to Colab memory limits.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> environment:laboratory, task:morphology, trait:architecture</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-1d43e9448655bf19951d4497935e2e98.ipynb"><img src="assets/previews/p-1d43e9448655bf19951d4497935e2e98.png" width="400" alt="Recomputed per-cluster biovolume dynamics over the 2014 Greifensee sampling period (notebook-created visualization of Script 8 outputs)" /></a><br><sub>Recomputed per-cluster biovolume dynamics over the 2014 Greifensee sampling period (notebook-created visualization of Script 8 outputs)</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

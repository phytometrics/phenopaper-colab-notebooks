# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 692 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　690 / 692 (99.7%)　·　**合格合計 / Passed**　26

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 26 |
| 要改訂 / Revision requested | 664 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 692 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–692](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 692.

| Paper and run details | Preview |
| --- | --- |
| **Characteristics of chlorophyll fluorescence in the light‐adapted state as indicators of plant leaf relative water content**<br><sub><b>Journal:</b> Applications in Plant Sciences<br><b>Authors:</b> Junqing Chen · Lijiang Fu · Ya Guo · Felix B. Fritschi · Jinglu Tan</sub><br><sub>public_id: <code>p-dbe8ba0bb7a0dac24ca9bf981de73e62</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-dbe8ba0bb7a0dac24ca9bf981de73e62) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1002/aps3.70090) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-dbe8ba0bb7a0dac24ca9bf981de73e62.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-dbe8ba0bb7a0dac24ca9bf981de73e62.ipynb) ![Validated 2026-12-28](https://img.shields.io/badge/validated-2026--12--28-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.18.34 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Reproduced Figures 2 and 4: pooled OLS regressions of NPQ, Y(II), PQ and Y(II)&#x27; vs RWC for Arabidopsis and spinach from the author&#x27;s embedded MATLAB data, with all computed R2/p matching the paper&#x27;s reported values; raw fluorometer time courses, Table 1 and Figures 3/6 are not reproducible from the deposit.</sub><br><sub><b>Review:</b> [改訂後に再レビュー合格 / Passed after revision](archive/p-dbe8ba0bb7a0dac24ca9bf981de73e62/README.md#revision-0f8b66f8f8ea) · v2</sub><br><br><sub><b>Semantic tags:</b> crop:arabidopsis, crop:spinach, modality:fluorescence, organ:leaf, task:physiology, trait:photosynthesis, trait:water_status</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-dbe8ba0bb7a0dac24ca9bf981de73e62.ipynb"><img src="assets/previews/p-dbe8ba0bb7a0dac24ca9bf981de73e62.png" width="400" alt="Arabidopsis leaf relative water content and four fluorescence indicators with pooled linear fits." /></a><br><sub>Arabidopsis leaf relative water content and four fluorescence indicators with pooled linear fits.</sub> |
| **A globally curated wheat image dataset enables biologically informative crop-specific vision foundation models**<br><sub><b>Journal:</b> Springer Science and Business Media LLC<br><b>Authors:</b> Shouyang Liu · Bing Han · Chen Zhu · Dong Han · Rui Yu · Songliang Cao · Jianhui Wu · Scott Chapman · Zijian Wang · Bangyou Zheng · Wei GUO · Marie Weiss · Benoit Solan · Andreas Hund · Lukas Roth · Kirchgessner Norbert · Andrea Visioni · Yufeng Ge · Wenjuan Li · Alexis Comar · Dong Jiang · Dejun Han · Fred Baret · Yanfeng Ding · Hao Lu</sub><br><sub>public_id: <code>p-e2727814ee437b33e6263d6b36f75784</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e2727814ee437b33e6263d6b36f75784) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.21203/rs.3.rs-7563096/v1) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Partially reproduces FoMo4Wheat&#x27;s linear probe on the six-class wheat growth-stage benchmark using the released frozen ViT-B/14, with the authors&#x27; 52-head grid; test-split head selection makes all scores exploratory.</sub><br><sub><b>Review:</b> [改訂後に再レビュー合格 / Passed after revision](archive/p-e2727814ee437b33e6263d6b36f75784/README.md#revision-b8aad3ea45f0) · v2</sub><br><br><sub><b>Semantic tags:</b> crop:wheat, organ:seed, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb"><img src="assets/previews/p-e2727814ee437b33e6263d6b36f75784.png" width="400" alt="Frozen wheat test features projected with t-SNE and colored by growth stage." /></a><br><sub>Frozen wheat test features projected with t-SNE and colored by growth stage.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

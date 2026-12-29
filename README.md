# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 694 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　694 / 694 (100.0%)　·　**合格合計 / Passed**　28

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 0 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 28 |
| 要改訂 / Revision requested | 666 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 694 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–694](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 694.

| Paper and run details | Preview |
| --- | --- |
| **Weakly-supervised boundary-aware keypoint network for maize seedling phenotyping.**<br><sub><b>Journal:</b> Plant phenomics (Washington, D.C.)<br><b>Authors:</b> Zhuge X, Zhu C, Guo X, Zhang J, Yu Q, Lin Z, Yang S, Li P, Hao X.</sub><br><sub>public_id: <code>p-b78eaea922ec539340d9f99245506acb</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b78eaea922ec539340d9f99245506acb) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.plaphe.2026.100308) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b78eaea922ec539340d9f99245506acb.ipynb) [![Compute: CPU + T4 GPU](https://img.shields.io/badge/compute-CPU%20%2B%20T4%20GPU-purple?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b78eaea922ec539340d9f99245506acb.ipynb) ![Validated 2026-12-29](https://img.shields.io/badge/validated-2026--12--29-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Single-image pretrained MaizeBKN inference: 6 seedling keypoints with confidence scores and boundary-enhancement maps on one MaizeSeedling-Calib sample; training, dataset-level AP and mm-length computation are out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-b78eaea922ec539340d9f99245506acb/0d09fdeae4237101d9f2ffd4df70f3d651b99991ff3c39483210c91c1e42b834-317897ab338a682132f03e18ef62fb5968ea55b3788a81dfc7a7a4eb17b6f016.json)</sub><br><br><sub><b>Semantic tags:</b> crop:maize, organ:whole_plant, task:morphology, task:pose, trait:architecture, trait:stress_response</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b78eaea922ec539340d9f99245506acb.ipynb"><img src="assets/previews/p-b78eaea922ec539340d9f99245506acb.png" width="400" alt="MaizeBKN predicted six seedling keypoints (P1-P6) with confidence scores overlaid on the sample image" /></a><br><sub>MaizeBKN predicted six seedling keypoints (P1-P6) with confidence scores overlaid on the sample image</sub> |
| **A Cross-Source, Leakage-Audited Benchmark: How Reliable Are Deep Learning Models for Grading Fruit Ripeness from Clean and Degraded Photographs?**<br><sub><b>Journal:</b> Journal not supplied<br><b>Authors:</b> Muhammad Ibrahim Tayyab · Abdullah Khan</sub><br><sub>public_id: <code>p-afedd62eddfa7cf2e2160ea92f0e649d</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-afedd62eddfa7cf2e2160ea92f0e649d) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.5281/zenodo.25691822) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-afedd62eddfa7cf2e2160ea92f0e649d.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-afedd62eddfa7cf2e2160ea92f0e649d.ipynb) ![Validated 2026-12-29](https://img.shields.io/badge/validated-2026--12--29-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Reproduces the paper&#x27;s tomato-dataset leakage audit: the authors&#x27; duplicate_audit.py finds 40.6% of a random file-level 70/10/20 held-out split byte-identical to training images (paper: ~41%), and the re-implemented Inception-v3+SVM recipe matches the published with-copies statistics (91.3±1.3 vs 91.4±1.4; copies 41.2 vs 41.2) while the copies-removed protocol runs ~7 points below the published 83.5±3.0.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-afedd62eddfa7cf2e2160ea92f0e649d/62cc0dc47cc5c5017943e40da802d21c2dabcc309d1b0fcf76cdb02336097251-1a90e656094f77cb1a04a133bba98700c89e2152d7ee34cf63a00de29e99191e.json)</sub><br><br><sub><b>Semantic tags:</b> crop:banana, crop:mango, crop:tomato, organ:fruit, task:classification, trait:reproductive_traits</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-afedd62eddfa7cf2e2160ea92f0e649d.ipynb"><img src="assets/previews/p-afedd62eddfa7cf2e2160ea92f0e649d.png" width="400" alt="Real sample photos per stage label from the Mendeley tomato dataset v1 (multiclass batch) audited in this reproduction." /></a><br><sub>Real sample photos per stage label from the Mendeley tomato dataset v1 (multiclass batch) audited in this reproduction.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

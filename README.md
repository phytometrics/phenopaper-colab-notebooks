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

**レビュー結果公開済み / Published reviews**　690 / 692 (99.7%)　·　**合格合計 / Passed**　21

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 21 |
| 要改訂 / Revision requested | 669 |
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
| **MGP2-YOLO: an efficient tomato leaf disease detection model for smart agricultural systems**<br><sub><b>Journal:</b> Signal, Image and Video Processing<br><b>Authors:</b> Xianyi Chen · Guocheng Zhang · Junfeng Wang · Yande Liu</sub><br><sub>public_id: <code>p-f99f65398d3792a2975656cf6b37507a</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-f99f65398d3792a2975656cf6b37507a) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1007/s11760-026-05907-0) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f99f65398d3792a2975656cf6b37507a.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f99f65398d3792a2975656cf6b37507a.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Evaluates the released MGP2-YOLO best.pt with the author&#x27;s val.py protocol on the public 1,083-image test split (measured mAP@50 0.696 vs 0.704 reported), with ground-truth-vs-prediction overlays; training and the FPS benchmark are out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-f99f65398d3792a2975656cf6b37507a/ffb27522d2a81269e31401b615730cd4de97a9c3cdeb57f3fb7710bbd0791cf3-8dd388f62c0cc418f8f552ca395b0f34d8f18552e6dd6137c90a1c9e46c23f95.json)</sub><br><br><sub><b>Semantic tags:</b> crop:tomato, organ:leaf, task:object_detection, task:stress_disease</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f99f65398d3792a2975656cf6b37507a.ipynb"><img src="assets/previews/p-f99f65398d3792a2975656cf6b37507a.png" width="400" alt="Test-split inputs with released ground-truth boxes (green) vs MGP2-YOLO predictions (red) from the author&#x27;s best.pt" /></a><br><sub>Test-split inputs with released ground-truth boxes (green) vs MGP2-YOLO predictions (red) from the author&#x27;s best.pt</sub> |
| **PMD-DETR: a lightweight strawberry disease detection model based on improved RT-DETR**<br><sub><b>Journal:</b> Frontiers in Plant Science<br><b>Authors:</b> Yueling Yan · Cunli Song · Jiaqi Wang</sub><br><sub>public_id: <code>p-b04d519b5b999923e0fe94321d0e661d</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b04d519b5b999923e0fe94321d0e661d) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3389/fpls.2026.2016483) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b04d519b5b999923e0fe94321d0e661d.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b04d519b5b999923e0fe94321d0e661d.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Loads the released PMD-DETR checkpoint with the authors&#x27; own runtime/evaluate code and reproduces the validation protocol on the bundled 307-image strawberry val split (AP50 90.08 vs paper 90.09) plus a single-image prediction; training, test split and FPS benchmark are out of scope, and the pinned fork requires a T4 GPU runtime.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-b04d519b5b999923e0fe94321d0e661d/6249474f9fcbb3cc70980e090e82130931aca5baa540e4bb10e5ef5f35de5e09-009955e05d14107cf9601bdc428a6aaee14791c29f15a0503239fef87ed1ce3e.json)</sub><br><br><sub><b>Semantic tags:</b> crop:strawberry, task:object_detection, task:stress_disease, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b04d519b5b999923e0fe94321d0e661d.ipynb"><img src="assets/previews/p-b04d519b5b999923e0fe94321d0e661d.png" width="400" alt="Validation image angular_leafspot14.jpg: original input, authors&#x27; reference annotation (polygon labels drawn as minimum boxes), and PMD-DETR prediction at conf 0.2 without NMS" /></a><br><sub>Validation image angular_leafspot14.jpg: original input, authors&#x27; reference annotation (polygon labels drawn as minimum boxes), and PMD-DETR prediction at conf 0.2 without NMS</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 702 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　702 / 702 (100.0%)　·　**合格合計 / Passed**　28

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 0 |
| 初回合格 / Passed on first review | 0 |
| 改訂済み・一部課題あり / Revised with known limitations | 2 |
| 改訂後に再レビュー合格 / Passed after revision | 28 |
| 要改訂 / Revision requested | 672 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 702 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–700](catalog/page-014.md)
- [Page 15: notebooks 701–702](catalog/page-015.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 702.

| Paper and run details | Preview |
| --- | --- |
| **VineVision: Mobile Multi-Camera Crop Monitoring for Mid-Size Greenhouse Tomato Production**<br><sub><b>Journal:</b> arXiv<br><b>Authors:</b> Ayush Shah · Kayen Mehta · Deen Parak · Shushawn Saha · Yousuf Zia</sub><br><sub>public_id: <code>p-8ffeabe63d8b8e6ebeab92fa2c21deee</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-8ffeabe63d8b8e6ebeab92fa2c21deee) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.48550/arxiv.2612.44081) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8ffeabe63d8b8e6ebeab92fa2c21deee.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8ffeabe63d8b8e6ebeab92fa2c21deee.ipynb) ![Validated 2027-01-02](https://img.shields.io/badge/validated-2027--01--02-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Author-backend pretrained inference on the bundled sample: 5 flower pollination-stage detections at confidence 0.25 or higher with verified pinned weights; ripeness model observed 0 detections on this flower-test sample; single-image demo, not dataset-level validation.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-8ffeabe63d8b8e6ebeab92fa2c21deee/fb1368121cc667f9ddebec7691a63eea921fb20d0f04876fea6bb5fc31752f5d-9ed4ff714b07e0dfeb1f7ff81e45991b04b6a3d8b11b90bcff122fb52333126c.json)</sub><br><br><sub><b>Semantic tags:</b> crop:tomato, environment:greenhouse, modality:rgb, modality:rgbd, organ:flower, organ:fruit, task:morphology, task:object_detection, trait:reproductive_traits</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8ffeabe63d8b8e6ebeab92fa2c21deee.ipynb"><img src="assets/previews/p-8ffeabe63d8b8e6ebeab92fa2c21deee.png" width="400" alt="Author sample test_image.jpg (left) beside this run&#x27;s flower-stage model predictions with confidence labels (right); predictions are model outputs, not author annotations." /></a><br><sub>Author sample test_image.jpg (left) beside this run&#x27;s flower-stage model predictions with confidence labels (right); predictions are model outputs, not author annotations.</sub> |
| **NPF-Net**<br><sub><b>Journal:</b> International Journal of Data Warehousing and Mining<br><b>Authors:</b> Ruqing Zhang · Cong Zhang · Bensong Dong · Xiaoling Li · Feng Xue</sub><br><sub>public_id: <code>p-3512ae79e98757d8b3e1142a2a9d53d7</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-3512ae79e98757d8b3e1142a2a9d53d7) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.4018/ijdwm.431819) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-3512ae79e98757d8b3e1142a2a9d53d7.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-3512ae79e98757d8b3e1142a2a9d53d7.ipynb) ![Validated 2027-01-01](https://img.shields.io/badge/validated-2027--01--01-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executes the authors&#x27; pinned NPF-Net verification suite (11 pytest checks of Eqs. 3-15, model/data integration, and a compact two-seed CPU training CLI run on deterministic fixtures) plus a fixture preview; dataset-level NBCD/CPDD results are out of scope because no data or checkpoints are publicly available.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-3512ae79e98757d8b3e1142a2a9d53d7/8b60dd44c22538f9e4b583955c89d1f5327b4b9418ebdaf4d7e3b557010087ca-d7682e03e644cad6585ce943157b35882cabc742c93a9d1d682d3f36788ee7b6.json)</sub><br><br><sub><b>Semantic tags:</b> environment:field, task:classification, task:segmentation, task:stress_disease, trait:disease_symptoms</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-3512ae79e98757d8b3e1142a2a9d53d7.ipynb"><img src="assets/previews/p-3512ae79e98757d8b3e1142a2a9d53d7.png" width="400" alt="Deterministic repository test fixtures (from test_npf.py): lesion-positive sample x1 with its annotation mask overlay and healthy sample x0 - synthetic inputs, not real NBCD/CPDD imagery" /></a><br><sub>Deterministic repository test fixtures (from test_npf.py): lesion-positive sample x1 with its annotation mask overlay and healthy sample x0 - synthetic inputs, not real NBCD/CPDD imagery</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

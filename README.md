# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 698 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　698 / 698 (100.0%)　·　**合格合計 / Passed**　28

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 0 |
| 初回合格 / Passed on first review | 0 |
| 改訂済み・一部課題あり / Revised with known limitations | 2 |
| 改訂後に再レビュー合格 / Passed after revision | 28 |
| 要改訂 / Revision requested | 668 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 698 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–698](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 698.

| Paper and run details | Preview |
| --- | --- |
| **RootHairML: A Simple Machine-Learning Tool for Quantifying Root Hairs.**<br><sub><b>Journal:</b> Methods in molecular biology (Clifton, N.J.)<br><b>Authors:</b> Motte H, Jourquin J, Vereecken K, Smet W, Beeckman T, Verwaeren J.</sub><br><sub>public_id: <code>p-e8e5158d66154899b1ee84a3a35d1608</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e8e5158d66154899b1ee84a3a35d1608) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1007/978-1-0716-5603-7_8) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e8e5158d66154899b1ee84a3a35d1608.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e8e5158d66154899b1ee84a3a35d1608.ipynb) ![Validated 2027-01-01](https://img.shields.io/badge/validated-2027--01--01-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; pinned RootHairML tutorial end to end in Colab: Random Forest trained on 3 embedded annotated root images, prediction and per-root-hair length measurement (pixels) on 2 unseen test images; chapter protocol and published accuracy are not reproduced (subscription-only).</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-e8e5158d66154899b1ee84a3a35d1608/68d69ce4c7a904f5f86b093a81691d7a1daf8333b18f96a54511907f8f34509d-dc2fa3c5cca1a456018b1346e4ce30a672de9e5aa31e44244fb1c670c8e53bd7.json)</sub><br><br><sub><b>Semantic tags:</b> organ:root, task:morphology, task:object_detection, trait:root_architecture</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e8e5158d66154899b1ee84a3a35d1608.ipynb"><img src="assets/previews/p-e8e5158d66154899b1ee84a3a35d1608.png" width="400" alt="Embedded sample img1.jpg with the authors&#x27; reference root hair tracings (left) and the derived training label image (right)" /></a><br><sub>Embedded sample img1.jpg with the authors&#x27; reference root hair tracings (left) and the derived training label image (right)</sub> |
| **OctPlantNet: An efficient and robust octree-based framework for synchronized semantic-instance segmentation of maize vegetative organs from terrestrial LiDAR point clouds**<br><sub><b>Journal:</b> Artificial Intelligence in Agriculture<br><b>Authors:</b> Xianda Huang · Wei Su · Xin Su · Zhi Li · Juepeng Zheng</sub><br><sub>public_id: <code>p-f44e9ea0db5c6f79131d28db83d37de4</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-f44e9ea0db5c6f79131d28db83d37de4) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.aiia.2026.11.009) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f44e9ea0db5c6f79131d28db83d37de4.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f44e9ea0db5c6f79131d28db83d37de4.ipynb) ![Validated 2026-12-28](https://img.shields.io/badge/validated-2026--12--28-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Downloads SHA256-verified, pinned maize point-cloud samples and paired 4096-point model inputs from the authors&#x27; repository, loads them with the authors&#x27; loader, visualizes instance/semantic annotations, and exports summary statistics; the unreleased network means no segmentation is reproduced.</sub><br><sub><b>Review:</b> [改訂済み・一部課題あり / Revised with known limitations](archive/p-f44e9ea0db5c6f79131d28db83d37de4/README.md#revision-834685cbd136) · v2</sub><br><br><sub><b>Semantic tags:</b> crop:maize, modality:point_cloud, organ:leaf, organ:stem, task:segmentation</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f44e9ea0db5c6f79131d28db83d37de4.ipynb"><img src="assets/previews/p-f44e9ea0db5c6f79131d28db83d37de4.png" width="400" alt="Author annotations for a maize plant and its paired 4096-point input. These are sample data, not model predictions." /></a><br><sub>Author annotations for a maize plant and its paired 4096-point input. These are sample data, not model predictions.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

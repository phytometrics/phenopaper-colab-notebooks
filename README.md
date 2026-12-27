# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 686 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　684 / 686 (99.7%)　·　**合格合計 / Passed**　16

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 16 |
| 要改訂 / Revision requested | 668 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 686 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–686](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 686.

| Paper and run details | Preview |
| --- | --- |
| **Cross-Dataset Generalization of Deep Learning Classifiers for Mango Fruit Diseases: A Leakage-Audited Benchmark**<br><sub><b>Journal:</b> AgriEngineering<br><b>Authors:</b> Diego Orozco-Gómez · Sergio-Hernando Ruiz-Obando · Jesús-Ignacio Calle-Pérez</sub><br><sub>public_id: <code>p-8204fdfe6e4f4a682f3ef2672c3b49f5</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-8204fdfe6e4f4a682f3ef2672c3b49f5) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3390/agriengineering0004751314) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8204fdfe6e4f4a682f3ef2672c3b49f5.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8204fdfe6e4f4a682f3ef2672c3b49f5.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; pinned analysis scripts unmodified on their shipped per-run archives to regenerate the paper&#x27;s tables, statistics and figures without retraining; training, image audit and Grad-CAM map generation are out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-8204fdfe6e4f4a682f3ef2672c3b49f5/5b28199e2b3cb22a2daae6e4a58702aac77a4fd4d58c8f91e71e4010fc25017f-6a89cad26d871e4feb732ab94a4cc388cb0736271260830cef52d17c4e271764.json)</sub><br><br><sub><b>Semantic tags:</b> crop:mango, organ:fruit, task:preprocessing</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-8204fdfe6e4f4a682f3ef2672c3b49f5.ipynb"><img src="assets/previews/p-8204fdfe6e4f4a682f3ef2672c3b49f5.png" width="400" alt="Figure 2 regenerated in Colab: cross-source macro-F1 matrices (in-source diagonal vs cross-dataset transfer) recomputed from the authors&#x27; shipped per-run results" /></a><br><sub>Figure 2 regenerated in Colab: cross-source macro-F1 matrices (in-source diagonal vs cross-dataset transfer) recomputed from the authors&#x27; shipped per-run results</sub> |
| **Knowledge-Integrated Explainable Deep Learning Framework for Robust Multicrop Plant Disease Diagnosis Applications**<br><sub><b>Journal:</b> Journal not supplied<br><b>Authors:</b> Nandi A, Chowdhury M, Dey J, Sengupta S, Das O, Alu S, Das AK.</sub><br><sub>public_id: <code>p-5457264d7de421548ed01faf2dfa986a</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-5457264d7de421548ed01faf2dfa986a) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.21203/rs.3.rs-11798669/v1) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-5457264d7de421548ed01faf2dfa986a.ipynb) [![Compute: CPU + T4 GPU](https://img.shields.io/badge/compute-CPU%20%2B%20T4%20GPU-purple?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-5457264d7de421548ed01faf2dfa986a.ipynb) ![Validated 2026-12-26](https://img.shields.io/badge/validated-2026--12--26-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executes the authors&#x27; complete KINN teacher-student training pipeline (ResNet-18 backbone, 8-concept knowledge branch, distillation losses) end to end in their own SMOKE_TEST configuration on the full 35,725-image 23-class Kaggle dataset, with test evaluation, bootstrap CI and single-image prediction; 1+1 epochs, so results demonstrate the pipeline and do not verify the paper&#x27;s 30-epoch 99.72% metrics.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-5457264d7de421548ed01faf2dfa986a/6ff25211604572ac7de70c1d58d2509b87414b389ca7444d9b5843b3ac235b0f-b01d88b17455bb63b6a465bcfd7c9e7de73e79bea27354074b14fbac06e7c5a7.json)</sub><br><br><sub><b>Semantic tags:</b> organ:leaf, organ:stem, task:classification</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-5457264d7de421548ed01faf2dfa986a.ipynb"><img src="assets/previews/p-5457264d7de421548ed01faf2dfa986a.png" width="400" alt="Sample input leaf images from the Kaggle plant-disease-detection v1 dataset with their true 23-class disease labels (one per class, first 8 classes)" /></a><br><sub>Sample input leaf images from the Kaggle plant-disease-detection v1 dataset with their true 23-class disease labels (one per class, first 8 classes)</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

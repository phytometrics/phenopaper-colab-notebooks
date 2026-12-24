# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 684 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　682 / 684 (99.7%)　·　**合格合計 / Passed**　12

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 12 |
| 要改訂 / Revision requested | 670 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 684 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–684](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 684.

| Paper and run details | Preview |
| --- | --- |
| **Physics-informed reconstruction of glutamate reporter signals across imaging gaps in wounded Arabidopsis leaves**<br><sub><b>Journal:</b> Journal not supplied<br><b>Authors:</b> Qian Z, Si C, Yau S, Yan M, Wu R.</sub><br><sub>public_id: <code>p-951311b5fa3700fe4cc6523bd1851d33</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-951311b5fa3700fe4cc6523bd1851d33) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.21203/rs.3.rs-11978064/v1) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-951311b5fa3700fe4cc6523bd1851d33.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-951311b5fa3700fe4cc6523bd1851d33.ipynb) ![Validated 2026-12-24](https://img.shields.io/badge/validated-2026--12--24-6c757d?style=flat-square) <br><sub><b>Generated with:</b> Generation conditions not recorded</sub><br><sub><b>Demonstration:</b> Retrained the authors&#x27; frozen Product compleX-PINN fit R0196 (AE2 central 30% imaging gap, seed 0, 4097 parameters) for the full 8000-step schedule on a Colab T4 via the authors&#x27; own CLI, then evaluated the withheld-frame reconstruction; a single record/seed without the authors&#x27; unavailable photometric post-fit is demonstrated.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-951311b5fa3700fe4cc6523bd1851d33/4f23ae7a9a9337cf321514dbed50b8c81c35368d9278bf26888e7928cdf760ac-b998ed14a5b81c7ffb6aaf9948e9101085b4d1179d7e606f2da08e520fed67d3.json)</sub><br><br><sub><b>Semantic tags:</b> crop:arabidopsis, organ:leaf, task:reconstruction</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-951311b5fa3700fe4cc6523bd1851d33.ipynb"><img src="assets/previews/p-951311b5fa3700fe4cc6523bd1851d33.png" width="400" alt="Observed deltaF/F maps of recording AE2 (training input, 12 frames) with wound-centre marker" /></a><br><sub>Observed deltaF/F maps of recording AE2 (training input, 12 frames) with wound-centre marker</sub> |
| **Multi-attentive deep learning and bio-inspired optimization for enhanced plant disease identification**<br><sub><b>Journal:</b> Scientific Reports<br><b>Authors:</b> D. Mohan · M. S. Girija</sub><br><sub>public_id: <code>p-6a34d29d49fc5d58adf08fd62f97a441</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-6a34d29d49fc5d58adf08fd62f97a441) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1038/s41598-026-83158-2) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6a34d29d49fc5d58adf08fd62f97a441.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6a34d29d49fc5d58adf08fd62f97a441.ipynb) ![Validated 2026-12-24](https://img.shields.io/badge/validated-2026--12--24-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Partial reproduction of the AAO-MARN data-preparation/reproducibility subsection on the paper-declared PlantVillage dataset: the authors&#x27; leakage guard rejects all five committed seeds (14 byte-identical duplicate pairs), a labeled minimal repair regenerates the manifest, and a clearly-labeled 2-epoch smoke training runs; the paper&#x27;s full-scale metrics are not reproduced and the paper&#x27;s stated test partition is inconsistent with the committed method.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-6a34d29d49fc5d58adf08fd62f97a441/01bc2232e05c4d271a0022568187a64925dc022aa12e6a6a515c48ee04454bfd-863bbcee5efa28e764e9a88531df72a06429fc4287ef70efdfa060fd667c4131.json)</sub><br><br><sub><b>Semantic tags:</b> crop:pepper, crop:potato, crop:tomato, environment:field, organ:leaf, organ:whole_plant, trait:disease_symptoms, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-6a34d29d49fc5d58adf08fd62f97a441.ipynb"><img src="assets/previews/p-6a34d29d49fc5d58adf08fd62f97a441.png" width="400" alt="Original leaf image, CLAHE result, SLIC-K-means lesion-mask overlay, and masked VGG16 input (unsupervised derived mask from the authors&#x27; preprocessing)" /></a><br><sub>Original leaf image, CLAHE result, SLIC-K-means lesion-mask overlay, and masked VGG16 input (unsupervised derived mask from the authors&#x27; preprocessing)</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 689 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　687 / 689 (99.7%)　·　**合格合計 / Passed**　21

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 21 |
| 要改訂 / Revision requested | 666 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 689 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–689](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 689.

| Paper and run details | Preview |
| --- | --- |
| **A globally curated wheat image dataset enables biologically informative crop-specific vision foundation models**<br><sub><b>Journal:</b> Springer Science and Business Media LLC<br><b>Authors:</b> Shouyang Liu · Bing Han · Chen Zhu · Dong Han · Rui Yu · Songliang Cao · Jianhui Wu · Scott Chapman · Zijian Wang · Bangyou Zheng · Wei GUO · Marie Weiss · Benoit Solan · Andreas Hund · Lukas Roth · Kirchgessner Norbert · Andrea Visioni · Yufeng Ge · Wenjuan Li · Alexis Comar · Dong Jiang · Dejun Han · Fred Baret · Yanfeng Ding · Hao Lu</sub><br><sub>public_id: <code>p-e2727814ee437b33e6263d6b36f75784</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e2727814ee437b33e6263d6b36f75784) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.21203/rs.3.rs-7563096/v1) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Linear-probe reproduction of FoMo4Wheat ViT-B/14 on the authors&#x27; wheat growth-stage benchmark (6 classes, frozen released checkpoint, full 52-head grid): measured balanced accuracy 92.71 and mAP 96.89 vs the paper&#x27;s 92.1/96.3; single seeded run on the archive&#x27;s own 600/2753 split, other benchmarks and pretraining out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-e2727814ee437b33e6263d6b36f75784/0aeedbe50cf036aea812d93021e6752d062be69556d7d66eb23d47d4e02f3ba8-ddbb90b8040850261a7e318fc901f1b3ab1fc5baded948aaa445c418cc90c4f0.json)</sub><br><br><sub><b>Semantic tags:</b> crop:wheat, organ:seed, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb"><img src="assets/previews/p-e2727814ee437b33e6263d6b36f75784.png" width="400" alt="Wheat growth-stage benchmark inputs (WGSP subset) with class-folder labels, as consumed by the frozen FoMo4Wheat linear probe" /></a><br><sub>Wheat growth-stage benchmark inputs (WGSP subset) with class-folder labels, as consumed by the frozen FoMo4Wheat linear probe</sub> |
| **A Fruit-Grouped, Confound-Aware Audit of Four-Sensor Durian Ripeness Classification on a Public Dataset**<br><sub><b>Journal:</b> Digital<br><b>Authors:</b> Jongsuk Kongsen · Sakon Chankhachon · Hathai Kaewkorn · Jakkarin Weekaew · Azim Zaliha Abd Aziz</sub><br><sub>public_id: <code>p-92468784a545e76ddba9eed474f1cb57</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-92468784a545e76ddba9eed474f1cb57) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3390/digital0004726002) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Regenerates the authors&#x27; revision-1b B1 analysis verbatim (timing controls refit from metadata, sensor procedures scored from shipped nested-family OOF) and reproduces the paper&#x27;s headline result that no sensor adds information beyond acquisition timing; Level-A cached-predictions scope only, raw 23.4 GB archives and CNN refits out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-92468784a545e76ddba9eed474f1cb57/b19cc98355bf7bbce5737f47ac4dd03ca23b842a2ca2ce87014177ffc60f61a9-4708e8b1ae6f7e5d8e481922326d326eb7ca14ff8d40576f5c039fba43ad04cf.json)</sub><br><br><sub><b>Semantic tags:</b> modality:spectral, modality:thermal, organ:fruit, task:classification, trait:growth_development</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb"><img src="assets/previews/p-92468784a545e76ddba9eed474f1cb57.png" width="400" alt="Ten-partition fold-mean macro-F1 with corrected-resampled-t 95% intervals: sensor procedures (blue, scored from the authors&#x27; shipped OOF) vs timing/metadata controls (grey, refit in Colab); the timing-only model T (0.834) sits above every sensor." /></a><br><sub>Ten-partition fold-mean macro-F1 with corrected-resampled-t 95% intervals: sensor procedures (blue, scored from the authors&#x27; shipped OOF) vs timing/metadata controls (grey, refit in Colab); the timing-only model T (0.834) sits above every sensor.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

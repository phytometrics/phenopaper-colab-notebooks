# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 704 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　704 / 704 (100.0%)　·　**合格合計 / Passed**　28

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 0 |
| 初回合格 / Passed on first review | 0 |
| 改訂済み・一部課題あり / Revised with known limitations | 2 |
| 改訂後に再レビュー合格 / Passed after revision | 28 |
| 要改訂 / Revision requested | 674 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 704 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 15: notebooks 701–704](catalog/page-015.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 704.

| Paper and run details | Preview |
| --- | --- |
| **Predicting Wheat Grain Yield Across Multiple Seasons Using UAV-Acquired Hyperspectral Field Data**<br><sub><b>Journal:</b> Remote Sensing<br><b>Authors:</b> Nathan Mellor · Andrew B. Riche · March Castle · David Steele · Parul Sehrawat · Malcolm J. Hawkesford · Michael P. Pound</sub><br><sub>public_id: <code>p-4fad58b35c5bc5344689f9974ac612d9</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-4fad58b35c5bc5344689f9974ac612d9) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3390/rs18244291) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-4fad58b35c5bc5344689f9974ac612d9.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-4fad58b35c5bc5344689f9974ac612d9.ipynb) ![Validated 2027-01-02](https://img.shields.io/badge/validated-2027--01--02-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Regenerates the paper&#x27;s Fig. 4 (2022 season: RMSE by flight date for NDVI, multi-index, ridge and pretrained 1D-CNN models with 5-fold CV, plus the 21/06/2022 prediction scatters) from the authors&#x27; pinned code, Zenodo data and released snapshots on a Colab CPU runtime; single-figure scope - no training and no dataset-level or cross-season claims are verified.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-4fad58b35c5bc5344689f9974ac612d9/dc6c9e337b0a587e8912f210792dd1d8278b30803bae8337fc533d70eeb88ac8-53957cfab686867710c6bb622b6979171babde52245d4033c709805ca9ee2e03.json)</sub><br><br><sub><b>Semantic tags:</b> crop:wheat, environment:aerial, environment:field, modality:spectral, organ:whole_plant, task:yield_biomass, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-4fad58b35c5bc5344689f9974ac612d9.ipynb"><img src="assets/previews/p-4fad58b35c5bc5344689f9974ac612d9.png" width="400" alt="Reproduced paper Fig. 4a: mean test RMSE (t/ha) of grain-yield prediction vs flight date across the 2022 season for NDVI, 16-index, ridge and pretrained 1D-CNN models (5-fold CV, split-plot sampling)" /></a><br><sub>Reproduced paper Fig. 4a: mean test RMSE (t/ha) of grain-yield prediction vs flight date across the 2022 season for NDVI, 16-index, ridge and pretrained 1D-CNN models (5-fold CV, split-plot sampling)</sub> |
| **Model-informed AI image analysis: a Bayesian framework for longitudinal maize phenotyping**<br><sub><b>Journal:</b> Plant Phenomics<br><b>Authors:</b> Haoming Wang · Chong Wang · Yawei Li · Cheng‐Ting Yeh · Patrick S. Schnable · Peng Liu</sub><br><sub>public_id: <code>p-f95f7275c8070f991ae6b203b7a8a9b4</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-f95f7275c8070f991ae6b203b7a8a9b4) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.plaphe.2026.100336) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f95f7275c8070f991ae6b203b7a8a9b4.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f95f7275c8070f991ae6b203b7a8a9b4.ipynb) ![Validated 2027-01-02](https://img.shields.io/badge/validated-2027--01--02-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; complete photo-free verification (verify.py at pinned commit 041dfc8) on Colab CPU: replays all 232+61 posterior records to 2.84e-14 cm, rebuilds Tables 1-3 and 113/117 article numbers, redraws Figures 2-4; photograph-dependent image processing is out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-f95f7275c8070f991ae6b203b7a8a9b4/d8f4914112cc4995edff20d742e4b86fcb4bce34b771e967592aad8c06efbb4f-bfc284b61dc8e0812be9a26ae6cc38e71c48f2585c26e72a1011a8a4b5e51afb.json)</sub><br><br><sub><b>Semantic tags:</b> crop:maize, environment:field, organ:whole_plant, task:morphology, task:time_series, task:tracking, trait:plant_height</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-f95f7275c8070f991ae6b203b7a8a9b4.ipynb"><img src="assets/previews/p-f95f7275c8070f991ae6b203b7a8a9b4.png" width="400" alt="Notebook-generated check of the paper&#x27;s released posterior (mean with 90% interval) against the posterior replayed from recorded image-derived numbers only, for plant C-M-0006-L_p02 (2024); max difference over all records and columns: 2.84e-14 cm." /></a><br><sub>Notebook-generated check of the paper&#x27;s released posterior (mean with 90% interval) against the posterior replayed from recorded image-derived numbers only, for plant C-M-0006-L_p02 (2024); max difference over all records and columns: 2.84e-14 cm.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

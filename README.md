# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 682 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　680 / 682 (99.7%)　·　**合格合計 / Passed**　12

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 2 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 12 |
| 要改訂 / Revision requested | 668 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 682 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–682](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 682.

| Paper and run details | Preview |
| --- | --- |
| **Decoding Frozen Vision Representations for Training-Free Few-Shot Pineapple Detection**<br><sub><b>Journal:</b> arXiv<br><b>Authors:</b> Manfred Gonzalez-Hernandez · Danny Xie-Li · Fabian Fallas-Moya · Camile Lendering · Joaquín Figueira · Erkut Akdag · Giacomo D&#x27;Amicantonio · Egor Bondarev</sub><br><sub>public_id: <code>p-66c309c808d37635799b26731d9bb94b</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-66c309c808d37635799b26731d9bb94b) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.48550/arxiv.2611.28442) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-66c309c808d37635799b26731d9bb94b.ipynb) [![Compute: T4 GPU](https://img.shields.io/badge/compute-T4%20GPU-blue?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-66c309c808d37635799b26731d9bb94b.ipynb) ![Validated 2026-12-24](https://img.shields.io/badge/validated-2026--12--24-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executed the authors&#x27; documented reproduction: all 19 golden-value/results tests pass and every table/figure is rebuilt from the committed per-seed records; on T4 a real DINOv2-B inference (seed 0, K=40, RGB) from the released 1.9 GB split archive reached IoU F1 0.591 vs the published seed-0 0.595 (AM-RADIO excluded for license; one-seed reduced scope).</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-66c309c808d37635799b26731d9bb94b/1ca2b156b9fb8e605f46ba6dcfad15b7754fad439799fb51a5da9752d8693314-7b8939f39b09b0f01c371f21fb8cb0e451e8143c8ac22017ecf73e5da862da6e.json)</sub><br><br><sub><b>Semantic tags:</b> crop:pineapple, environment:aerial, environment:field, modality:mri_pet, organ:whole_plant, task:counting, task:morphology, task:object_detection</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-66c309c808d37635799b26731d9bb94b.ipynb"><img src="assets/previews/p-66c309c808d37635799b26731d9bb94b.png" width="400" alt="Rebuilt paper Figure 2: IoU F1 vs support size (RGB / depth / RGB+D) on the pineapple test split, regenerated from the authors&#x27; committed per-seed records" /></a><br><sub>Rebuilt paper Figure 2: IoU F1 vs support size (RGB / depth / RGB+D) on the pineapple test split, regenerated from the authors&#x27; committed per-seed records</sub> |
| **UAV-assisted GWAS identifies candidate loci associated with tuber yield and maximum canopy area in autotetraploid potato.**<br><sub><b>Journal:</b> Frontiers in Plant Science<br><b>Authors:</b> Jack L. Bosanquet · Filipe de Jesus Colwell · Michael Tweddle · Phatchareeya Waiphara · Hannah Smith · Glenn Bryan · Ankush Prashar · Lindsey Compton</sub><br><sub>public_id: <code>p-74c50974ea919b0f3be58e58f4785a9e</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-74c50974ea919b0f3be58e58f4785a9e) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3389/fpls.2026.1988795) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-74c50974ea919b0f3be58e58f4785a9e.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-74c50974ea919b0f3be58e58f4785a9e.ipynb) ![Validated 2026-12-24](https://img.shields.io/badge/validated-2026--12--24-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Re-runs the authors&#x27; pinned GWASpoly v2.13 pipeline: BLUEs regenerated from the raw phenotype CSV match the published BLUEs at r=1.0, the re-implemented 5,034-SNP/279-cultivar filtering matches the authors&#x27; file marker-for-marker, and the K-method QTLs (m.eff and Bonferroni) are identical to the authors&#x27; bundled reference outputs; UAV imaging, DAPC/STRUCTURE regeneration and GxE variants are out of scope.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-74c50974ea919b0f3be58e58f4785a9e/46990bea3dc1a727717abcce2634ee01c3adfd0292035deb648ef1bb47a51ec0-e6850b6fe750eca115887c178031565774d57839e2b1f08c95a7ff403611ffb1.json)</sub><br><br><sub><b>Semantic tags:</b> crop:potato, environment:aerial, organ:whole_plant, task:annotation_qc, trait:architecture, trait:stress_response, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-74c50974ea919b0f3be58e58f4785a9e.ipynb"><img src="assets/previews/p-74c50974ea919b0f3be58e58f4785a9e.png" width="400" alt="Manhattan plot of the regenerated yield GWAS (2-dom dosage model, K correction, GWASpoly v2.13) with the m.eff significance threshold" /></a><br><sub>Manhattan plot of the regenerated yield GWAS (2-dom dosage model, K correction, GWASpoly v2.13) with the m.eff significance threshold</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

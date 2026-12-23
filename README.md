# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 678 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　674 / 678 (99.4%)　·　**合格合計 / Passed**　12

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 4 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 12 |
| 要改訂 / Revision requested | 662 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 678 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–678](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 678.

| Paper and run details | Preview |
| --- | --- |
| **UAV-based Effective LAI inversion and cross-scale mapping in mature trellised kiwifruit orchards using canopy geometry and texture**<br><sub><b>Journal:</b> Computers and Electronics in Agriculture<br><b>Authors:</b> Wenjie Li · Jianping Qian · Linghuan Ouyang · Qian Chen · Zhen Wang · Zhenzhong Lei · Jiali Li · 邱哲明 · Hongen Liu · Yongqiang Zheng</sub><br><sub>public_id: <code>p-b084d5b36d783744576902739902fc3c</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b084d5b36d783744576902739902fc3c) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.compag.2026.112826) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b084d5b36d783744576902739902fc3c.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b084d5b36d783744576902739902fc3c.ipynb) ![Validated 2026-12-23](https://img.shields.io/badge/validated-2026--12--23-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; unmodified scripts 01-03 from the pinned release zip (commit 9b36e03) on the released 82-tree table: LOOCV model comparison reproduces SVR R2=0.759/RMSE=0.272/RPD=2.051 and the published SVR equation to within 4e-5; orchard-scale mapping (scripts 04-09) is out of scope as its UAV raster inputs are not public.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> environment:aerial, organ:whole_plant, task:morphology</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b084d5b36d783744576902739902fc3c.ipynb"><img src="assets/previews/p-b084d5b36d783744576902739902fc3c.png" width="400" alt="LOOCV observed-vs-predicted Effective LAI for PLSR, Linear SVR, Random Forest and BPNN on crown radius + Tex_Cor (author script 02; SVR R2=0.759 matches the released reference)." /></a><br><sub>LOOCV observed-vs-predicted Effective LAI for PLSR, Linear SVR, Random Forest and BPNN on crown radius + Tex_Cor (author script 02; SVR R2=0.759 matches the released reference).</sub> |
| **Use of images for disease detection in leaves and fruits of Physalis Peruviana (goldenberry) using image classification: safeguarding phytosanitary integrity in Physalis peruviana**<br><sub><b>Journal:</b> Frontiers in Artificial Intelligence<br><b>Authors:</b> Marco Yandún-Velasteguí · Luis Rivera · Eithan Yandún-Mora</sub><br><sub>public_id: <code>p-b9be29348b766ecd5ae80dafdeff0f21</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b9be29348b766ecd5ae80dafdeff0f21) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3389/frai.2026.1982308) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b9be29348b766ecd5ae80dafdeff0f21.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b9be29348b766ecd5ae80dafdeff0f21.ipynb) ![Validated 2026-12-23](https://img.shields.io/badge/validated-2026--12--23-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Executed the paper&#x27;s Section 3.1.1 leaf-clustering preprocessing (MobileNetV2 ImageNet features + KMeans k=5, author commit e0625c76) on a 50-image deterministic sample of the authors&#x27; CC-BY-4.0 Zenodo deposit; not a reproduction of the supervised 20-class classifier or its accuracy.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> environment:field, organ:fruit, organ:leaf, organ:stem, organ:whole_plant, task:classification, task:object_detection, task:stress_disease</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-b9be29348b766ecd5ae80dafdeff0f21.ipynb"><img src="assets/previews/p-b9be29348b766ecd5ae80dafdeff0f21.png" width="400" alt="Sampled Physalis peruviana leaf photographs labeled by author class (clase_1/clase_4) before clustering (Zenodo record 23983161, CC-BY-4.0)" /></a><br><sub>Sampled Physalis peruviana leaf photographs labeled by author class (clase_1/clase_4) before clustering (Zenodo record 23983161, CC-BY-4.0)</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

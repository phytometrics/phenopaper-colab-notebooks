# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 688 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　685 / 688 (99.6%)　·　**合格合計 / Passed**　21

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 3 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 21 |
| 要改訂 / Revision requested | 664 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 688 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–688](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 688.

| Paper and run details | Preview |
| --- | --- |
| **A Fruit-Grouped, Confound-Aware Audit of Four-Sensor Durian Ripeness Classification on a Public Dataset**<br><sub><b>Journal:</b> Digital<br><b>Authors:</b> Jongsuk Kongsen · Sakon Chankhachon · Hathai Kaewkorn · Jakkarin Weekaew · Azim Zaliha Abd Aziz</sub><br><sub>public_id: <code>p-92468784a545e76ddba9eed474f1cb57</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-92468784a545e76ddba9eed474f1cb57) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3390/digital0004726002) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Regenerates the authors&#x27; revision-1b B1 analysis verbatim (timing controls refit from metadata, sensor procedures scored from shipped nested-family OOF) and reproduces the paper&#x27;s headline result that no sensor adds information beyond acquisition timing; Level-A cached-predictions scope only, raw 23.4 GB archives and CNN refits out of scope.</sub><br><sub><b>Review:</b> レビュー記録未公開 / No published review</sub><br><br><sub><b>Semantic tags:</b> modality:spectral, modality:thermal, organ:fruit, task:classification, trait:growth_development</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-92468784a545e76ddba9eed474f1cb57.ipynb"><img src="assets/previews/p-92468784a545e76ddba9eed474f1cb57.png" width="400" alt="Ten-partition fold-mean macro-F1 with corrected-resampled-t 95% intervals: sensor procedures (blue, scored from the authors&#x27; shipped OOF) vs timing/metadata controls (grey, refit in Colab); the timing-only model T (0.834) sits above every sensor." /></a><br><sub>Ten-partition fold-mean macro-F1 with corrected-resampled-t 95% intervals: sensor procedures (blue, scored from the authors&#x27; shipped OOF) vs timing/metadata controls (grey, refit in Colab); the timing-only model T (0.834) sits above every sensor.</sub> |
| **The Euler Characteristic Transform enables classification of complex plant shapes and prediction of leaf venation from blade geometry**<br><sub><b>Journal:</b> The New phytologist<br><b>Authors:</b> Ayub Y, McGuire-Scullen S, Percival S, Weaver WN, Karki N, Yahiaoui W, Astudillo-Pavón K, Barrios A, Check JC, Colchado-López J, Dolgikh BA, Espinosa-Martínez DV, Fu Q, Galvan-Lara KM, García-Chávez JN, Garcia-Rios S, Grabb CN, Guadir-Lara GE, Hawkins JC, Hendrickson CL, Hightower AT, Hurtado-Olvera JJ, Kianian S, Lennon J, Li Z, Li J, Lieb B, Lin J, López-Sánchez P, Luna-Alvarez M, Martínez-Martínez C, Montemayor-Lara A, Moreno NA, Obisesan IA, Pérez-Flores O, Pimentel-Ruiz C, Pineda-Hernández E, Purvis C, Sharpe L, Smail S, Tajik F, Temple JA, Ticoras MA, Trusky JK, Van Wyk JJ, Villarreal-Huerta D, Wang EX, Willey N, Zheng J, Montgomery BL, Romero-Hernandez A, Josephs EB, Migicovsky Z, Diaz-Garcia L, Husbands AY, Smith SA, Laiadi Z, VanBuren R, Rougon-Cardoso A, Munch E, Chitwood DH.</sub><br><sub>public_id: <code>p-22d7aba627595c61f324fff90a46fb19</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-22d7aba627595c61f324fff90a46fb19) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1111/nph.71848) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-22d7aba627595c61f324fff90a46fb19.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-22d7aba627595c61f324fff90a46fb19.ipynb) ![Validated 2026-12-27](https://img.shields.io/badge/validated-2026--12--27-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Reduced-scale reproduction of the paper&#x27;s ECT-to-CNN leaf classification: committed-checkpoint forensics (degenerate majority-class weights, documented) plus training the authors&#x27; CNN on 4 Li-2017 figshare classes with the authors&#x27; pinned code, reaching 0.947 held-out accuracy on 244 outlines (CPU, 4 of 16 classes).</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-22d7aba627595c61f324fff90a46fb19/941a2c53332c6c32721f3e57cf848cafbbb66c6628af1c56c67af033d014f83c-3f58404aadaa3ae0ceb49490584467fdc18dc22d84369a607080facf011444af.json)</sub><br><br><sub><b>Semantic tags:</b> crop:grapevine, organ:leaf, task:classification, task:morphology, task:reconstruction, trait:architecture, trait:leaf_traits</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-22d7aba627595c61f324fff90a46fb19.ipynb"><img src="assets/previews/p-22d7aba627595c61f324fff90a46fb19.png" width="400" alt="Held-out Li-2017 test outlines per class: raw input (top) beside its 64x64 radial ECT image (bottom), titled with the true class and the trained model&#x27;s top-1 prediction and confidence." /></a><br><sub>Held-out Li-2017 test outlines per class: raw input (top) beside its 64x64 radial ECT image (bottom), titled with the true class and the trained model&#x27;s top-1 prediction and confidence.</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 697 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　697 / 697 (100.0%)　·　**合格合計 / Passed**　28

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 0 |
| 初回合格 / Passed on first review | 0 |
| 改訂済み・一部課題あり / Revised with known limitations | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 28 |
| 要改訂 / Revision requested | 669 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 697 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–697](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 697.

| Paper and run details | Preview |
| --- | --- |
| **Attention-Enhanced ConvNeXt for Plant Disease Classification on a Large and Diverse Dataset**<br><sub><b>Journal:</b> Agris on-line Papers in Economics and Informatics<br><b>Authors:</b> Avinash Chaudhari · Kuntesh Jani · Deven Pandya · Ravi Sheth</sub><br><sub>public_id: <code>p-e6de6fdef7881437ff9aead016181f03</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e6de6fdef7881437ff9aead016181f03) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.7160/aol.2026.180403) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e6de6fdef7881437ff9aead016181f03.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e6de6fdef7881437ff9aead016181f03.ipynb) ![Validated 2026-12-29](https://img.shields.io/badge/validated-2026--12--29-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Recomputes the paper&#x27;s attention-ablation statistics (per-run accuracy/macro P-R-F1, duplicate-removal metrics, McNemar tests, paired bootstrap CIs) from the authors&#x27; nine stored per-image prediction CSVs with their own pinned script; recomputation of released results only, no retraining.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-e6de6fdef7881437ff9aead016181f03/8ce16af4fe51e918b619952370caa83fc09a896217d3e6eeafaba483af8c2bcf-2863c3011149d82c022aac2e357bd4b164093f9c042d5ed3c384b237a71f332f.json)</sub><br><br><sub><b>Semantic tags:</b> organ:whole_plant, task:classification, task:stress_disease, trait:disease_symptoms</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e6de6fdef7881437ff9aead016181f03.ipynb"><img src="assets/previews/p-e6de6fdef7881437ff9aead016181f03.png" width="400" alt="Notebook-created visualization of the recomputed Δmacro-F1 per seed with 95% bootstrap intervals (counterpart of the article&#x27;s Table 3)" /></a><br><sub>Notebook-created visualization of the recomputed Δmacro-F1 per seed with 95% bootstrap intervals (counterpart of the article&#x27;s Table 3)</sub> |
| **Improving generalization in tomato disease and fruit segmentation through large-scale simulation**<br><sub><b>Journal:</b> Artificial Intelligence in Agriculture<br><b>Authors:</b> Xingjian Li · Weilong He · Dilip Raj Panthee · Inga M. Meadows · Charles Fleming · Tianlong Chen · Lirong Xiang</sub><br><sub>public_id: <code>p-60aad3415ecb92f2fd35f13d178210b5</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-60aad3415ecb92f2fd35f13d178210b5) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1016/j.aiia.2026.11.013) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-60aad3415ecb92f2fd35f13d178210b5.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-60aad3415ecb92f2fd35f13d178210b5.ipynb) ![Validated 2026-12-30](https://img.shields.io/badge/validated-2026--12--30-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Streams the authors&#x27; public TomatoCastle &#x27;sample&#x27; stereo RGBD subset through their pinned builder (minimal NumPy-2/streaming compatibility patches), remaps rendered color labels to the 16 semantic classes with the authors&#x27; verbatim example_load.py mapping, and visualizes/exports one pair&#x27;s reference annotations; no model training or inference is reproduced.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-60aad3415ecb92f2fd35f13d178210b5/d08dbb003577006205a524caf161f24b0b7f861113d9b6d303f682264590dc39-69ccd1ebfc4943a266d00c8851354cc679bca2813bb79ae1b3425c700995630c.json)</sub><br><br><sub><b>Semantic tags:</b> crop:tomato, environment:field, modality:stereo, organ:fruit, organ:whole_plant, task:segmentation, trait:disease_symptoms</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-60aad3415ecb92f2fd35f13d178210b5.ipynb"><img src="assets/previews/p-60aad3415ecb92f2fd35f13d178210b5.png" width="400" alt="TomatoCastle sample stereo pair train[0]: left/right RGB inputs with the authors&#x27; color-to-16-class semantic ID map (reference annotation), depth, and instance map" /></a><br><sub>TomatoCastle sample stereo pair train[0]: left/right RGB inputs with the authors&#x27; color-to-16-class semantic ID map (reference annotation), depth, and instance map</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

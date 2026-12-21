# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 659 AI-verified notebooks" /></a></p>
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

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| 未レビュー / Not yet reviewed | 341 |
| レビュー通過 / Review passed | 0 |
| レビュー後改訂 / Revised after review | 5 |
| 要改訂 / Revision requested | 313 |
| 根拠不足 / Insufficient evidence | 0 |

Each status refers to the current public version. **Revised after review** opens the revision notes and the passed re-review.
**レビュー後改訂**から、公開版の変更内容と再レビュー結果を確認できます。

### Notebook index

No matching public review is recorded for notebooks labeled **Not yet reviewed**. **未レビュー**は、公開中の版に対応するレビュー記録がない状態です。

Browse all 659 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–659](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 659.

| Paper and run details | Preview |
| --- | --- |
| **Multiparametric Regressions and Machine Learning: UAV Imagery for Temperature Prediction of Irrigated Forage Cactus in the Brazilian Semiarid.**<br><sub><b>Journal:</b> Sensors (Basel, Switzerland)<br><b>Authors:</b> da Silva EGFA, Almeida TAB, Melo RE, Lima JLMP, Santos Júnior JA, Montenegro AAA.</sub><br><sub>public_id: <code>p-0053c3ae155d7d545f1abbda93f7fbb4</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-0053c3ae155d7d545f1abbda93f7fbb4) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3390/s26196327) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-0053c3ae155d7d545f1abbda93f7fbb4.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-0053c3ae155d7d545f1abbda93f7fbb4.ipynb) ![Validated 2026-12-18](https://img.shields.io/badge/validated-2026--12--18-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; pinned regression algorithm (Fernandez-E/Regressao @ 24ea80c) headlessly in Colab on the repository&#x27;s synthetic demo input teste.txt across all nine model families; outputs are tool-demonstration results on synthetic data and do not reproduce the paper&#x27;s request-only field-dataset tables.</sub><br><sub><b>Review:</b> [レビュー後改訂 / Revised after review](archive/p-0053c3ae155d7d545f1abbda93f7fbb4/README.md#revision-72fead651279) · v2</sub><br><br><sub><b>Semantic tags:</b> environment:aerial, environment:field, modality:spectral, modality:thermal, organ:whole_plant, task:physiology, trait:temperature</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-0053c3ae155d7d545f1abbda93f7fbb4.ipynb"><img src="assets/previews/p-0053c3ae155d7d545f1abbda93f7fbb4.png" width="400" alt="Synthetic cactus temperature demo: input versus fitted values for the best in-sample regression. The diagonal marks equality. No held-out field observations are shown." /></a><br><sub>Synthetic cactus temperature demo: input versus fitted values for the best in-sample regression. The diagonal marks equality. No held-out field observations are shown.</sub> |
| **Phenomic and genomic prediction of agronomic and quality traits in bread wheat across contrasting environments.**<br><sub><b>Journal:</b> Frontiers in plant science<br><b>Authors:</b> Fania F, Esposito S, Puglisi D, Spadanuda P, Angione G, Colella I, Pecorella I, Moreau L, Rincent R, Pecchioni N, De Vita P.</sub><br><sub>public_id: <code>p-aa39f7253d3610a36cd5ccbb9a726505</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-aa39f7253d3610a36cd5ccbb9a726505) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.3389/fpls.2026.1987458) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-aa39f7253d3610a36cd5ccbb9a726505.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-aa39f7253d3610a36cd5ccbb9a726505.ipynb) ![Validated 2026-12-21](https://img.shields.io/badge/validated-2026--12--21-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Scenario-1 within-environment GP vs PP vs GP+PP prediction of heading date (BBCH59, deposited as GDD) for 162 wheat RILs in 2022 with 80/20 CV x10: PP (r=0.66) and GP+PP (r=0.67) far exceed GP (r=0.24), matching the paper&#x27;s qualitative finding; the paper&#x27;s GPC/GPD traits are absent from its cited Figshare deposit, so those published accuracies remain unreproduced.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-aa39f7253d3610a36cd5ccbb9a726505/952db55c2b7b2617dd443c20876b02ec5304be19ba36a7f22108200178c188ac-7abab28f8e5ba095fece6c1c5db7605c10acc46937aac47fb41cb9efc2e482fd.json)</sub><br><br><sub><b>Semantic tags:</b> crop:wheat, modality:spectroscopy, organ:seed, trait:plant_height, trait:yield</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-aa39f7253d3610a36cd5ccbb9a726505.ipynb"><img src="assets/previews/p-aa39f7253d3610a36cd5ccbb9a726505.png" width="400" alt="Scenario-1 prediction accuracy (Pearson r, mean+-sd over 10 paired 80/20 CV replicates) for heading date (HD) and BBCH30 in the RIL population, 2022: phenomic (PP) and combined (GP+PP) models clearly outperform genomic (GP)." /></a><br><sub>Scenario-1 prediction accuracy (Pearson r, mean+-sd over 10 paired 80/20 CV replicates) for heading date (HD) and BBCH30 in the RIL population, 2022: phenomic (PP) and combined (GP+PP) models clearly outperform genomic (GP).</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

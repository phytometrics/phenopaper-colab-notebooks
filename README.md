# PhenoPaper Colab notebooks

<!-- publication-summary:start -->
<p align="center"><a href="#notebooks"><img src="assets/notebook-montage.png" width="100%" alt="PhenoPaper × Google Colab — 662 AI-verified notebooks" /></a></p>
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

**レビュー結果公開済み / Published reviews**　460 / 662 (69.5%)　·　**合格合計 / Passed**　8

| Current notebook status / 公開版のレビュー状態 | Count / 件数 |
| --- | ---: |
| レビュー記録未公開 / No published review | 202 |
| 初回合格 / Passed on first review | 0 |
| 改訂後に再レビュー合格 / Passed after revision | 8 |
| 要改訂 / Revision requested | 452 |
| 根拠不足 / Insufficient evidence | 0 |

各Notebookは公開中の版で1回だけ集計します。記録未公開には審査中・公開待ちも含みます。要改訂のまま修正作業が進んでいる場合があります。改訂後の合格件数は初回合格と分けています。

Each notebook counts once. Pending reviews and unpublished results appear under **No published review**. A revision in progress keeps its published status. Open **Passed after revision** for change notes and the re-review.

### Notebook index

Browse all 662 AI-verified notebooks in the alphabetical catalog pages below.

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
- [Page 14: notebooks 651–662](catalog/page-014.md)

<!-- notebook-index:end -->

## Failed attempts

[Failed reproduction attempts](FAILED.md) — failed runs and recorded reasons.

## Unverified references

[Unverified and incomplete notebooks](UNVERIFIED.md) — drafts and stopped attempts, with reasons. Excluded from the AI-verified count.

## Notebooks

<!-- publication-table:start -->

Showing the 2 most recently published notebooks of 662.

| Paper and run details | Preview |
| --- | --- |
| **Non-intersecting leaf insertion algorithm for tree structure models.**<br><sub><b>Journal:</b> Interface focus<br><b>Authors:</b> Åkerblom M, Raumonen P, Casella E, Disney MI, Danson FM, Gaulton R, Schofield LA, Kaasalainen M.</sub><br><sub>public_id: <code>p-e4b072580408394b2887551aed4840b8</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e4b072580408394b2887551aed4840b8) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1098/rsfs.2017.0045) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e4b072580408394b2887551aed4840b8.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e4b072580408394b2887551aed4840b8.ipynb) ![Validated 2026-12-21](https://img.shields.io/badge/validated-2026--12--21-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Runs the authors&#x27; pinned MATLAB FaNNI implementation unmodified on Octave 8.4 in Colab, inserting 10 m2 of non-intersecting leaves into the repository&#x27;s embedded example QSM; oak-tree validation is out of scope (request-only data) and leaf placements differ from MATLAB due to Octave&#x27;s random stream.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-e4b072580408394b2887551aed4840b8/7e72951a2204d94c990f1e3fbcdb648c7bf36e3ed87ce84b1546b4a7b9e929f3-1cb97fbb2274b6e7d25e4d13cc520b62492160549f7b07d6fd4e4f3d6a2c6a01.json)</sub><br><br><sub><b>Semantic tags:</b> modality:point_cloud, organ:leaf, task:morphology, trait:leaf_traits</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-e4b072580408394b2887551aed4840b8.ipynb"><img src="assets/previews/p-e4b072580408394b2887551aed4840b8.png" width="400" alt="FaNNI result: example QSM (brown) with the 209 accepted non-intersecting leaves (green), side and top views" /></a><br><sub>FaNNI result: example QSM (brown) with the 209 accepted non-intersecting leaves (green), side and top views</sub> |
| **Digitization of natural objects with micro CT and photographs.**<br><sub><b>Journal:</b> PloS one<br><b>Authors:</b> Ijiri T, Todo H, Hirabayashi A, Kohiyama K, Dobashi Y.</sub><br><sub>public_id: <code>p-cf1cafa8d933e957dcad2b03c1ab5396</code></sub><br><br>[![Open in PhenoPaper](https://img.shields.io/badge/Open_in-PhenoPaper-356859?style=flat-square)](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-cf1cafa8d933e957dcad2b03c1ab5396) [![DOI paper](https://img.shields.io/badge/DOI-paper-326CE5?style=flat-square)](https://doi.org/10.1371/journal.pone.0195852) [![Open in Colab](https://img.shields.io/badge/Open_in-Colab-F9AB00?style=flat-square&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-cf1cafa8d933e957dcad2b03c1ab5396.ipynb) [![Compute: CPU](https://img.shields.io/badge/compute-CPU-lightgrey?style=flat-square)](https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-cf1cafa8d933e957dcad2b03c1ab5396.ipynb) ![Validated 2026-12-21](https://img.shields.io/badge/validated-2026--12--21-6c757d?style=flat-square) <br><sub><b>Generated with:</b> OpenCode 1.19.6 · spark-local/GLM-5.3-Flash · variant: high</sub><br><sub><b>Demonstration:</b> Verifies the released silhouette-based camera calibration for one photo of the gViola specimen with an exact Python port of the paper&#x27;s matching cost (0.577 vs author-reported 0.360, both below the 0.7 discard threshold), refines it with the ported steepest-descent search, and back-projects the photo into a 5000x5000 texture atlas; single-specimen single-photo scope, no graph-cut stitching or occlusion synthesis.</sub><br><sub><b>Review:</b> [要改訂 / Revision requested](reviews/records/p-cf1cafa8d933e957dcad2b03c1ab5396/d0167ca5b97fccd471a899bbff21156529f1d3d4a1b4bed625f5f0c2ff2917d1-eee6ab7babf02aaeeb6a1585a95bef3a02e588505ff1026b18e0ceb5659431df.json)</sub><br><br><sub><b>Semantic tags:</b> modality:xray_ct, task:reconstruction</sub> | <a href="https://colab.research.google.com/github/phytometrics/phenopaper-colab-notebooks/blob/main/notebooks/p-cf1cafa8d933e957dcad2b03c1ab5396.ipynb"><img src="assets/previews/p-cf1cafa8d933e957dcad2b03c1ab5396.png" width="400" alt="Silhouette matching at the author-released camera: red = photo silhouette boundary (input), blue = CT mesh rendered at the released camera parameters" /></a><br><sub>Silhouette matching at the author-released camera: red = photo silhouette boundary (input), blue = CT mesh rendered at the released camera parameters</sub> |

<!-- publication-table:end -->

## Validation and limitations

Each notebook contains saved outputs from a recorded Colab run, with its pinned sources, input/output description, adaptations, and limitations. Runtime availability and package compatibility can change. AI-generated content is not guaranteed to be error-free.

各ノートブックに、実行結果、出典、入力・出力、変更点、制約を記録しています。

## Maintainers

See [PUBLISHING.md](PUBLISHING.md) for the notebook validation and publication procedure.

## Sources and rights

Each notebook identifies its paper, implementation, pinned revision, asset provenance, and known license or reuse limitations. Preview images are figures saved by the notebooks; check the upstream terms documented in each notebook before reusing code, weights, images, or paper content.

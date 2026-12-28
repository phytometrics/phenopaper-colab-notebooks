# A globally curated wheat image dataset enables biologically informative crop-specific vision foundation models

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e2727814ee437b33e6263d6b36f75784) · [Current notebook](../../notebooks/p-e2727814ee437b33e6263d6b36f75784.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-27

Source commit: `9cd1f3e9f917dde962bcc0efa10a6bb2ee1ca1d4`

![Initial preview](initial-preview.png)

Wheat growth-stage benchmark inputs (WGSP subset) with class-folder labels, as consumed by the frozen FoMo4Wheat linear probe

## Revision `b8aad3ea45f0`

[Reason and findings](../../reviews/records/p-e2727814ee437b33e6263d6b36f75784/0aeedbe50cf036aea812d93021e6752d062be69556d7d66eb23d47d4e02f3ba8-ddbb90b8040850261a7e318fc901f1b3ab1fc5baded948aaa445c418cc90c4f0.json) · [Passed re-review](../../reviews/records/p-e2727814ee437b33e6263d6b36f75784/b8aad3ea45f0332b683abe7a25108c61bfe2b743bc2277e91619e707c4e21196-f1317e6bebcbbe607740504804dbc3e754b20c51eda5af28492c8f370eb57a59.json)

Shows all six growth stages and identifies the feature plot coordinates and ground-truth labels.

Validation: The verified T4 run downloads the public artifacts, extracts frozen features, and trains all 52 heads on the disclosed archive split. The input preview covers all six classes, and the thumbnail labels unitless coordinates and ground-truth colors. Test-selected scores are exploratory; no baseline or paper performance comparison is claimed, and no scores from Supplementary Table 8 are quoted.

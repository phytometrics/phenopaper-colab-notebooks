# Using positional information to provide context for biological image analysis with MorphoGraphX 2.0.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-e8142f6e0df1ab90d09ef95bfa02a47e) · [Current notebook](../../notebooks/p-e8142f6e0df1ab90d09ef95bfa02a47e.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-05

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Fig 4E data: the authors&#x27; segmented gynoecium surface mesh (parsed from MGXM 2.0) colored by their exported cell minor-axis-length heat values

## Revision `687d73cbd54c`

[Reason and findings](../../reviews/records/p-e8142f6e0df1ab90d09ef95bfa02a47e/8c0429fbe588ca7d2f8821270ba47740cad93ab941fdd4ef1079e86e41d55d71-2f3777bcfa36505608d3e09019426a2e2d7c17edc8a5b661634d4562d9763ac3.json) · [Passed re-review](../../reviews/records/p-e8142f6e0df1ab90d09ef95bfa02a47e/687d73cbd54c642683b37de4815ae21170cd08a5f8aea622d4b91210a27aec00-0b0a70debffe0c19c6c1c0ecad7405cce720a538b3fcd40e32336e5167db611a.json)

Pins the exact per-cell measure table, separates author reference labels from Python predictions in the figures, and verifies one-to-one reference coverage of all 867 cells. Reports solver status, split agreement, a majority-class baseline, and a training-only scaling sensitivity check. A fresh CPU Colab run and independent Sol re-review verified the released notebook and preview.

Validation: The CPU run uses the intended measure export and regenerates the comparisons. The attached plots distinguish author references from new predictions and document adaptations to Figure 4E–H. SVM agreement is 85.6 percent across 867 cells and 83.8 percent on non-training cells, versus a 39.5 percent baseline. This is single-specimen reference agreement, not paper performance or held-out biological accuracy.

# TechnodoseViti: Experimental modelling for the prediction of phytosanitary product deposits within the plant canopy in viticultureApplication to dose expression and precision viticultureAgronomic Innovations 88, 29-43.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-c9cf8016d89b7b8785af1c446d491bb5) · [Current notebook](../../notebooks/p-c9cf8016d89b7b8785af1c446d491bb5.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-27

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Terre Blanche LiDAR track (794 3-m segments, Lambert-93 coordinates), coloured by applied dose (% of homologated dose) from the authors&#x27; pinned embedded CSV (commit f9bb1302).

## Revision `ec21c19e4e7f`

[Reason and findings](../../reviews/records/p-c9cf8016d89b7b8785af1c446d491bb5/9152058d3a107bef19c923769344c6d1ca982cf3a1e88e87e2b9f2ddd3cf53b1-684972a59c816cd32163fbf3a3b105df67f36d5fe9df2c21e728a4b830cea02e.json) · [Passed re-review](../../reviews/records/p-c9cf8016d89b7b8785af1c446d491bb5/ec21c19e4e7f7a473df66c11a2c79a8d003afd430469b7167d690f1cba7e3f47-3009d39a2c63dc5ebd7bb05b8ca93e3bc3c1396b5d43aba5b7773881dade68f3.json)

Adds segment alignment and dose comparisons for paired tracks and cross-checks the service statistics in Python.

Validation: The verified Colab run computes service statistics from eight pinned tracks, cross-checks the reported summaries in Python, and saves all six scenario rows. For both hypotheses, the paired tracks have matching segment counts, aligned coordinates, and zero dose mismatches. The replacement thumbnail is readable. This checks analysis of precomputed doses, not model calibration, exact web-view parity, or paper-level performance.

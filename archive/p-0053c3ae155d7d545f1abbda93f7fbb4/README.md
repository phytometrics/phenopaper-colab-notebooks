# Multiparametric Regressions and Machine Learning: UAV Imagery for Temperature Prediction of Irrigated Forage Cactus in the Brazilian Semiarid.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-0053c3ae155d7d545f1abbda93f7fbb4) · [Current notebook](../../notebooks/p-0053c3ae155d7d545f1abbda93f7fbb4.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-17

Source commit: `bf91c72dd85215f1bad5e5234609a7e48ab67a85`

![Initial preview](initial-preview.png)

1:1 observed-vs-predicted scatter for the best demo model (7-factor multiple regression, full-file R2 on the synthetic teste.txt input)

## Revision `72fead651279`

[Reason and findings](../../reviews/records/p-0053c3ae155d7d545f1abbda93f7fbb4/a89dcaf771e3ef82ab514548a9de7f41ca9a6abf3d0d27d01e60ef88e15605e4-a0a6c17d3c55e22e041719b4fc3373538a929b82dc1c1706518b4ee5ff7bf21c.json) · [Passed re-review](../../reviews/records/p-0053c3ae155d7d545f1abbda93f7fbb4/72fead65127924c2f74ccd4514cb9d4fc714d7625b5c4f873ae247955b67eece-f7bc3905963e56cbb08fadb557f9a64b44a92a5158b8eccfb86f8de343ed11fb.json)

Clarifies the synthetic inputs, download checks and full-file fits across nine regression families. Labels the fitted values and separates this demonstration from field-data validation.

Validation: The fresh CPU run supports the declared synthetic demonstration of all nine pinned regression families. Download sizes and digest-prefix logging now match the record. The figures and thumbnail distinguish synthetic inputs from fitted values and label the fits as in-sample. This pass does not verify claims about paper Section 2.5 or reproduce field-data performance.

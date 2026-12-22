# Towards a global arctic-alpine model for Near-infrared reflectance spectroscopy (NIRS) predictions of foliar nitrogen, phosphorus and carbon content.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-2765a41262772161b0c7489c7293281a) · [Current notebook](../../notebooks/p-2765a41262772161b0c7489c7293281a.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-19

Source commit: `443ff1b672c2890e768fba179df4a2fbb49c6350`

![Initial preview](initial-preview.png)

Predicted vs measured foliar nitrogen (% DW) for the authors&#x27; deposited model applied to their deposited 100-sample test dataset (1:1 line shown; notebook-created plot).

## Revision `c1e892323504`

[Reason and findings](../../reviews/records/p-2765a41262772161b0c7489c7293281a/87de66c3be07f2087985836e741d46f25fcc4e5ac0be26ebd52e8d2d24ca36de-bb9c70dc46dca39935e73d0821151aa1b98279a9d28d689ff8b8a91afe77f297.json) · [Passed re-review](../../reviews/records/p-2765a41262772161b0c7489c7293281a/c1e892323504e675e7de14217e1fd9490d54a03876572d6348675a28bdc8be44-d6f88273764064a9c9f37d649ab5ae052721dd05f6bafa2a84d757edb02ca48e.json)

Clarifies the measured and predicted axes, units and agreement metrics, and explains why the deposited test set cannot establish independent validation performance.

Validation: The verified Colab run applies the deposited frozen foliar nitrogen model and computes agreement with measured values for all one hundred samples in the deposited test file. Both plots are inspectable, and the thumbnail is byte-identical to the saved prediction scatter. Calibration overlap and equivalence to the authors&#x27; validation metrics are explicitly unverified; this is not a reproduction of paper performance.

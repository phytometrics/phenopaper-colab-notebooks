# FvCB-augmented machine learning surrogate for coupled C3 leaf gas exchange

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-3ece9b7f2c5fc79ab10c45cebee6a435) · [Current notebook](../../notebooks/p-3ece9b7f2c5fc79ab10c45cebee6a435.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-20

Source commit: `13c11f0f368351ad21275aebcc0e5614560e9d58`

![Initial preview](initial-preview.png)

Measured NRMSE (%) of the FvCB-augmented surrogate versus training-set size for Anet, gs, Ci and Tleaf on the deposited 1M-row test design (replicate 1; notebook-created plot, paper Figure 2 counterpart).

## Revision `d62e6d92a74c`

[Reason and findings](../../reviews/records/p-3ece9b7f2c5fc79ab10c45cebee6a435/267edbd46da5ca19f2c4824379be75668730d1f996899fc27da552394fcfe88f-f4b4e7abe3f568e1b2aebd65915f52a5a7aed2064d93c53acb90bb4d0dadb895.json) · [Passed re-review](../../reviews/records/p-3ece9b7f2c5fc79ab10c45cebee6a435/d62e6d92a74c68993bcd805a366ca0e6ab2d4b99a5c24fa273a2e3fe452ec84b-79408d499402ea65925c31c3454df3eeaba45ace878a699332a220a35ca4cd89.json)

The verified CPU run re-scored all twenty deposited replicate-one models on the million-row final test design and ran both diagnostic scripts. All matched scores met the stated tolerances. The saved outputs distinguish the two temperature peaks and disclose the uncovered VPD tail. The deposited five-replicate values are context, not reproduced paper results.

Validation: The verified CPU run re-scored all twenty deposited replicate-one models on the million-row final test design and ran both diagnostic scripts. All matched scores met the stated tolerances. The saved outputs distinguish the two temperature peaks and disclose the uncovered VPD tail. The deposited five-replicate values are context, not reproduced paper results.

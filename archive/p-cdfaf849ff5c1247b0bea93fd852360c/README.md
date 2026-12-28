# Modelling of pome fruit pollen performance using machine learning.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-cdfaf849ff5c1247b0bea93fd852360c) · [Current notebook](../../notebooks/p-cdfaf849ff5c1247b0bea93fd852360c.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-11-29

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Predicted vs actual germination rate on the 68-record validation set (ANN, Adam optimizer, paper-text 3-input configuration)

## Revision `62e7a2394ba4`

[Reason and findings](../../reviews/records/p-cdfaf849ff5c1247b0bea93fd852360c/ca645661eeabd2c760e9265f6921137675704d1d4d489974a6b461dd9988094d-ca1b6b3d860d64c4edc395bb0667da8fb1280bdd46d764fd7ad9dac02ceb05d4.json) · [Passed re-review](../../reviews/records/p-cdfaf849ff5c1247b0bea93fd852360c/62e7a2394ba44d1dccfc0ac2d7bcccc4da1391ab7b9e659c594c0dcaa7437868-30fcd0e0f2743aab65db4cfc891526865d47ab7880ad6af91bba276e18a4a908.json)

Labels the training curves and distinguishes the optimizer comparison from the separate five-input result.

Validation: The saved CPU run verifies the pinned CSV and computes validation scores for three ANN optimizers and a linear baseline. All four ANN runs report completed epochs. The attached figures resolve the prior image and labeling issues. The five-input score is a separate numerical match, not a reproduction of Table 2 performance. The Modelling and Results, Table 2 passages remain unverified.

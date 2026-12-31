# OctPlantNet: An efficient and robust octree-based framework for synchronized semantic-instance segmentation of maize vegetative organs from terrestrial LiDAR point clouds

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-f44e9ea0db5c6f79131d28db83d37de4) · [Current notebook](../../notebooks/p-f44e9ea0db5c6f79131d28db83d37de4.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-07

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Paired OctPlantNet released sample corn_0303: pre-VFPS annotated cloud colored by author instance labels (left) and its 4096-point model input colored by author stem/leaf semantic labels (right); renderings created by this notebook from the authors&#x27; annotations.

## Revision `834685cbd136`

[Reason and findings](../../reviews/records/p-f44e9ea0db5c6f79131d28db83d37de4/62fdd41c7305fd90e01c6d6ef4d22518518edc24d09e5b239b540f73b787119d-2c1f040d2171c56ea66e1834fbfacc3791eeea1b6bf26a2e335580cdd4363a64.json) · [Known limitations · review requested changes](../../reviews/records/p-f44e9ea0db5c6f79131d28db83d37de4/834685cbd136fdf01d744564acc55bb1dd363fea98884ffab4bec25f64d6ce54-9af73ecbcaf19f5246090715a5a243cd67de04819b36db3f35282ff1ecc568d7.json)

The fresh run verifies the pinned files, uses the authors&#x27; loader on all eight files, and exports computed statistics. The paired thumbnail clearly distinguishes annotations from model output. In the four-plant overview, two distinct instance labels share a color. No segmentation or performance is reproduced.

Validation: The fresh run verifies the pinned files, uses the authors&#x27; loader on all eight files, and exports computed statistics. The paired thumbnail clearly distinguishes annotations from model output. In the four-plant overview, two distinct instance labels share a color. No segmentation or performance is reproduced.

# From Pixels to Diagnosis: Implementing and Evaluating a CNN Model for Tomato Leaf Disease Detection

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-0b2abe7b96bc135697b6921d84cf8eea) · [Current notebook](../../notebooks/p-0b2abe7b96bc135697b6921d84cf8eea.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-31

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Deterministic test samples per class with ground-truth label vs model prediction and confidence (green correct, red wrong)

## Revision `d17a749064b6`

[Reason and findings](../../reviews/records/p-0b2abe7b96bc135697b6921d84cf8eea/a002a71f7c3a0d832c1ae1710e379b9e8a2d968ecd8dc94603c63b158e612602-7385fb2ee817c3c607f22a7d426ea166e9e7849d488463b4573f19be8733fc00.json) · [Passed re-review](../../reviews/records/p-0b2abe7b96bc135697b6921d84cf8eea/d17a749064b62d29408e8a92484e1eea19d9e2d2a344d81be2426d5521b476db-3ff1755fdf368e13f75995fac11c7edd69ed9a485b34cc8ee4d0d8532a7c55ec.json)

Distinguishes reference labels from model predictions and reports mean cross-entropy in nats separately from the paper table. The CPU evaluation uses the released checkpoint and the repository test split.

Validation: The fresh CPU run evaluated the released CNN checkpoint on all 1,100 repository test images and computed accuracy and mean cross-entropy from its predictions. The attached figures distinguish inputs, reference labels, and predictions. Loss is reported in nats, separate from the quoted Table 1 value. The numerical match does not establish equivalence to the paper’s Section 4 protocol. Training and benchmark performance reproduction are out of scope.

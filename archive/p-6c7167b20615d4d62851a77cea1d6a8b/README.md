# Apple Leaf Disease Detection Using Transfer Learning

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-6c7167b20615d4d62851a77cea1d6a8b) · [Current notebook](../../notebooks/p-6c7167b20615d4d62851a77cea1d6a8b.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-26

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

One author test image per class with the author ground-truth label and the GoogLeNet prediction overlaid

## Revision `150f59a86867`

[Reason and findings](../../reviews/records/p-6c7167b20615d4d62851a77cea1d6a8b/f8a403f9a295a2aaecff95153e53a711e9fa238dc9f470e71c7635fddc0b7cfc-066262fad6f229ee958deca75598b62bb0ec9d06451130856ae91f2d927ea6c9.json) · [Passed re-review](../../reviews/records/p-6c7167b20615d4d62851a77cea1d6a8b/150f59a86867879e22365b98c75bd9beeea4b91e27df66aebe90f60f2d77917b-e4b9eb0c22e540cd513ab2fbc049a18c296194bdbb038dba91e3e6b9084c83e1.json)

Documents checkpoint compatibility and reconstructs the confusion matrix from per-image predictions on the bundled test split.

Validation: The verified fresh CPU run passed checkpoint compatibility and evaluated all six hundred thirty-four bundled test images. The matrix is counted directly from the rows exported to CSV, and its totals and accuracy agree with the split inventory and saved results. The thumbnail distinguishes reference labels from predictions. This validates the inference demo, not the paper&#x27;s reported performance.

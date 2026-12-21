# A multi-task deep learning-based approach to identify and assess dry root rot disease in chickpea.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-a9054ee37fbd531f77ffafad5cc8674e) · [Current notebook](../../notebooks/p-a9054ee37fbd531f77ffafad5cc8674e.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-07

Source commit: `f9c10b00b9f1c5bfe156597b253f0850eaa268cc`

![Initial preview](initial-preview.png)

Author example camera roots with this run&#x27;s ViT MTL 2Cls-1R predictions overlaid: predicted class (CONTROL/DRR) and 0-5 severity score per image

## Revision `3f511e6fb43b`

[Reason and findings](../../reviews/records/p-a9054ee37fbd531f77ffafad5cc8674e/c2804eba8784c1d4faeacd1072b62e12a4a4c2acf3f288bbf47bad7402d3ec88-634d278c83025b2096b4e9acb887a94cd7d08c8f8ed26888760959cb39daef8c.json) · [Passed re-review](../../reviews/records/p-a9054ee37fbd531f77ffafad5cc8674e/3f511e6fb43b20ba7cb9d9ff6de530b53bcd47ed44aacdc6234ba2ea2caf3263-1dd864d9f11eec32a41f86f5132946034fb75a1acc30a7575357846d77989c32.json)

Verifies the model download and CPU inference for eight repository samples. Separates folder labels from predictions and explains the lack of reference severity annotations.

Validation: The verified fresh CPU run satisfies the earlier acceptance condition: the release download completed, the intended SavedModel loaded, and the exported CSV contains model-generated class and severity predictions for all eight images. The hash-checked repository photos are a demonstration sample, not a representative test set. The preview and thumbnail distinguish folder labels from predictions and make clear that severity has no reference annotation. Training and performance reproduction are out of scope; the paper’s Table 1 figures were not independently verified.

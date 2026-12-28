# A data‐driven image extraction and analysis pipeline for plant phenotyping in controlled environments

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-4f6790541459c0a5a9f94f1f4e097108) · [Current notebook](../../notebooks/p-4f6790541459c0a5a9f94f1f4e097108.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-10

Source commit: `c3e27cb27596873a74f2181d336bea602b2ab287`

![Initial preview](initial-preview.png)

Embedded example multispectral plant: our pseudo-RGB composite and full-frame NDVI (author pinned code) vs the authors&#x27; reference outputs at the pinned commit.

## Revision `3102c7f1fa3d`

[Reason and findings](../../reviews/records/p-4f6790541459c0a5a9f94f1f4e097108/9244fc7ed72de24f6d0adc08fe2d79fcff79a2fca9c6624f14f4627f1282edd3-7d5890057c6afa35ac80aac0237b858a4b27edf9dc60a033991bb997ad4a1f69.json) · [Passed re-review](../../reviews/records/p-4f6790541459c0a5a9f94f1f4e097108/3102c7f1fa3d917e3da3ac9b36a0e909d5fee62d3f80c8afbfc282b60ad94337-62c116b68dbe03cb92444d8f042eab51d56c90979efdd598995a5c7758adf49b.json)

Separates the diagnostic composite from the reference and reports the band statistics and PCA results.

Validation: The verified fresh CPU run computes forty-eight vegetation indices and reports band statistics and complete three- and four-component PCA summaries for one embedded sample. The saved figures and thumbnail distinguish inputs, computed outputs, and author references. The composite discrepancy is documented, and full-frame versus masked NDVI is compared only qualitatively. This does not establish feature parity or paper-level performance.

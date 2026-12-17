# Floral organ semantic segmentation from Chinese Cymbidium orchid images via architecture adaptation and fine-tuning of the Segment Anything model

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-57ec37c05a5ec64c43fccdc195ee50d5) · [Current notebook](../../notebooks/p-57ec37c05a5ec64c43fccdc195ee50d5.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-15

Source commit: `44feacaabb036e100da3341bd4c4a7c7bb6be608`

![Initial preview](initial-preview.png)

Input test image with the authors&#x27; expert reference annotation (middle) and the SAM&amp;LOSS prediction overlay from this run (right); colormap: red=sepal, cyan=petal, yellow=labellum, green=gynostemium.

## Revision `d474bb070f57`

[Reason and findings](../../reviews/records/p-57ec37c05a5ec64c43fccdc195ee50d5/af6251bc2875ea94cfc26993f659d38e61751cf1e8cea1734205f1350dd2f0a0-3dc958d794301ce7c682f35db3d7c6bf1573048947ae176cf76cedc5ee9763ba.json) · [Passed re-review](../../reviews/records/p-57ec37c05a5ec64c43fccdc195ee50d5/d474bb070f5791b3eb2706732bf386ac55153d2e98781f612a9886317be73dbf-06cd3e71cbdce949773644ecd816fda45431df25ddf8538802748d167c3b33b6.json)

Verified exact photo/reference pairing, checkpoint transfer and model loading; clarified decoder reconstruction assumptions and diagnostic-only scores, and regenerated the input/reference/prediction panel. Source test materials by Wu et al. (OrchidSAM, Frontiers in Plant Science 17:2019857) carry the repository CC BY 4.0 reuse notice; the current panel is an adaptation with predictions. Fresh T4 execution occurred on 2026-12-17; the December 15 annotation in the notebook refers to the initial version.

Validation: The fresh T4 run verifies checkpoint loading and regenerates prompt-free predictions and metrics for three logged photo and RGB reference pairs. The attached result panel matches those pairs and distinguishes inputs, annotations, and predictions. The same images informed decoder selection, so scores are diagnostic only. The decoder remains a reconstruction hypothesis, and paper Section 3.2 was not independently verified.

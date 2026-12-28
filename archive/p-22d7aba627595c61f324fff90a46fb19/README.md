# The Euler Characteristic Transform enables classification of complex plant shapes and prediction of leaf venation from blade geometry

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-22d7aba627595c61f324fff90a46fb19) · [Current notebook](../../notebooks/p-22d7aba627595c61f324fff90a46fb19.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-27

Source commit: `5643e6362238d06179b689d229aad81dda951c9b`

![Initial preview](initial-preview.png)

Held-out Li-2017 test outlines per class: raw input (top) beside its 64x64 radial ECT image (bottom), titled with the true class and the trained model&#x27;s top-1 prediction and confidence.

## Revision `419b40b5f79d`

[Reason and findings](../../reviews/records/p-22d7aba627595c61f324fff90a46fb19/941a2c53332c6c32721f3e57cf848cafbbb66c6628af1c56c67af033d014f83c-3f58404aadaa3ae0ceb49490584467fdc18dc22d84369a607080facf011444af.json) · [Passed re-review](../../reviews/records/p-22d7aba627595c61f324fff90a46fb19/419b40b5f79d7b0f31f63ed5ba119b9a79d032461962bcfa4c7d1757c7d00dbd-fa57ea551a67cb5dce60086cb4dfa09c5978a90f31c8c34d56c30566278c095f.json)

Separates checkpoint probes from the trained classifier and compares held-out performance with the constant-class baseline.

Validation: The verified CPU run supports the four-class repository demonstration. All four checkpoint probes predicted Tomato; the separately trained model got 224 of 240 filename-held-out outlines correct, versus 60 of 240 for the constant-class baseline. The figures distinguish raw outlines, ECT inputs, true labels, and predictions. These results establish neither source-leaf generalization nor paper performance.

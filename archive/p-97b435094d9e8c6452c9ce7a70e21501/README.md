# Automated Physical Feature Extraction of Namdokmai Sithong Mangoes Using YOLOv8 and Image Processing Techniques

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-97b435094d9e8c6452c9ce7a70e21501) · [Current notebook](../../notebooks/p-97b435094d9e8c6452c9ce7a70e21501.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-26

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Authors&#x27; pipeline on the bundled input.jpg: YOLOv8 fruit+peduncle boxes with the HSV-mask major axis and two perpendicular minor-axis measurements overlaid.

## Revision `ffd5f3cb3797`

[Reason and findings](../../reviews/records/p-97b435094d9e8c6452c9ce7a70e21501/a4db7a79bcf83b56142a644f0f79e42d085b622c71169c33f835708545710c4c-cc7aa3d5184b76dac0799f0121ed46546dc83ac101b5dc5e835cabbfa44cd02b.json) · [Known limitations · review requested changes](../../reviews/records/p-97b435094d9e8c6452c9ce7a70e21501/ffd5f3cb37971cfc133218c441bd16a50b385f116322fdee429490688b1b272e-441ddfff618c51f8f2d2e5aaa74b1fd114b8feb1a622578776a9c83c13647060.json)

The verified CPU run computes fruit and peduncle detections and HSV axis measurements on one bundled sample. The attached final figure distinguishes predictions and computed geometry from ground truth, but its measurement labels remain hard to read at thumbnail size. This is not a reproduction of paper performance.

Validation: The verified CPU run computes fruit and peduncle detections and HSV axis measurements on one bundled sample. The attached final figure distinguishes predictions and computed geometry from ground truth, but its measurement labels remain hard to read at thumbnail size. This is not a reproduction of paper performance.

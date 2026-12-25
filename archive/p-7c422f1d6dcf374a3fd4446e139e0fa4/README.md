# MPRT-DETR: Multi-Platform Real-Time Rice Panicle Detection and Counting Based on the Transformer Method and Complex Field Imagery

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-7c422f1d6dcf374a3fd4446e139e0fa4) · [Current notebook](../../notebooks/p-7c422f1d6dcf374a3fd4446e139e0fa4.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-26

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Demo test image: authors&#x27; reference labels (87 panicles, green) vs released best.pt predictions (100 panicles, red)

## Revision `bd678f86e764`

[Reason and findings](../../reviews/records/p-7c422f1d6dcf374a3fd4446e139e0fa4/c25aab6b0910d0b8691d5a79a8a69c2dbbd30ae589622938ef08d6c9a517a860-4cab6fa5b4c38d1b662e306ae8b68e785ad12ef4ebebbbc00539c636371a485c.json) · [Passed re-review](../../reviews/records/p-7c422f1d6dcf374a3fd4446e139e0fa4/bd678f86e76442fbdf6be6f85493b836bc868c299df25b6f97a7d85ffb02bbaf-8d4b40f5346a5d3d38064dada75ec62ab2fa72aa151949f41552e45d692f8349.json)

Checks inference settings against the pinned prediction script, reports box coordinates and compares the count with the reference labels on one image. The result is limited to this example.

Validation: The verified CPU run used the pinned fork and released checkpoint. The saved output shows that the inference parameters match the pinned predict script, with one image selected instead of the test directory. The labeled comparison and pixel-coordinate table support the reported count of one hundred detections versus eighty-seven reference annotations. This is a one-image plausibility check, not a benchmark reproduction.

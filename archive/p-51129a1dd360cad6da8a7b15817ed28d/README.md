# LabelStoma: A tool for stomata detection based on the YOLO algorithm

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-51129a1dd360cad6da8a7b15817ed28d) · [Current notebook](../../notebooks/p-51129a1dd360cad6da8a7b15817ed28d.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-28

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Held-out test patch 0_4_1044: reference stomata annotation (green, left) vs the released YOLOv3 detections (red, right); 4 of 5 reference boxes matched at IoU 0.5 or higher.

## Revision `ff8d1d03e523`

[Reason and findings](../../reviews/records/p-51129a1dd360cad6da8a7b15817ed28d/1e58d1beaa287ac8da94c9e6bc255d042c0e0491668e62e8d4c64e5cdadaa918-5fb10aac52fd3646c155ad7e019bf88436666e16ace846ff9f26cc4fe23a0192.json) · [Passed re-review](../../reviews/records/p-51129a1dd360cad6da8a7b15817ed28d/ff8d1d03e523877a00e340972f75103ef876a7d3b3b8553fb280854cc557a802-7fd09fcdc69a7c07d063a78226c94ad1f17abda55125cb26f329af74d792aedc.json)

Matches four detections to distinct reference boxes, identifies the unmatched reference and explains the XML image size discrepancy.

Validation: The recorded CPU run downloads and loads the model, computes four detections, and writes a Pascal VOC style XML. The attached figures and pixel tables distinguish predictions from references and support four distinct IoU matches and one unmatched reference. Despite the XML size mismatch, the boxes visibly align with the sample. This is a one-image demonstration, not evidence of held-out or dataset-level performance.

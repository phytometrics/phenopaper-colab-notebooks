# Toward Real Scenery: A Lightweight Tomato Growth Inspection Algorithm for Leaf Disease Detection and Fruit Counting

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-80730c30ac62d7bc89356349e127135b) · [Current notebook](../../notebooks/p-80730c30ac62d7bc89356349e127135b.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-09

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

img_test sample (left) beside the authors&#x27; draw_inferences overlay from YOLO-TGI-N ONNX inference (green=Healthy leaf, red=Tomato fruit, yellow=Unhealthy leaf).

## Revision `ffe2ee7f25d7`

[Reason and findings](../../reviews/records/p-80730c30ac62d7bc89356349e127135b/42fa072a89849320fc1456f16c991875fa87be7b3aa06b5946c28064896b98f3-f967296c7b14ea5296aabad82fdc79939d5553bcb65b8ec47a2121259f4b5d28.json) · [Passed re-review](../../reviews/records/p-80730c30ac62d7bc89356349e127135b/ffe2ee7f25d7bc985a711f9426c6b5403ea5fe9bc92b11ba090361a41b8e6301-0e40df72babb00930716d7178f8de6d5a87eff58084f382a8b85b7fccd9fef4a.json)

Pairs the original images with the CPU detection results and explains the square bounding boxes.

Validation: The verified CPU run downloads the released weights and generates detections from the pinned repository samples. The saved figure is inspectable in the supplied thumbnail and clearly separates raw input from predictions. The square-box limitation is disclosed, and no unsupported runtime estimate, reference comparison, or benchmark claim remains.

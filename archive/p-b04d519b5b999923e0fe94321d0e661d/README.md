# PMD-DETR: a lightweight strawberry disease detection model based on improved RT-DETR

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b04d519b5b999923e0fe94321d0e661d) · [Current notebook](../../notebooks/p-b04d519b5b999923e0fe94321d0e661d.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-27

Source commit: `886000d700462c257e95090ac10ac53a94534d2c`

![Initial preview](initial-preview.png)

Validation image angular_leafspot14.jpg: original input, authors&#x27; reference annotation (polygon labels drawn as minimum boxes), and PMD-DETR prediction at conf 0.2 without NMS

## Revision `d52f132db650`

[Reason and findings](../../reviews/records/p-b04d519b5b999923e0fe94321d0e661d/6249474f9fcbb3cc70980e090e82130931aca5baa540e4bb10e5ef5f35de5e09-009955e05d14107cf9601bdc428a6aaee14791c29f15a0503239fef87ed1ce3e.json) · [Passed re-review](../../reviews/records/p-b04d519b5b999923e0fe94321d0e661d/d52f132db650a2a8fcf5494f1b907b3ca3cb6d5297ce8e0d06138d8d3450bf88-6ccee8a07be685511d8a0f55186e8a4fc2aedd025f56ee0be48d3f74d1d019a9.json)

The saved T4 run verifies the checkpoint, generates predictions on the bundled example, and computes metrics on all 307 validation images with no corrupt entries reported. The attached preview clearly separates input, reference annotations, and predictions and has a readable confidence key. The notebook reports local measurements without claiming paper parity. Training is out of scope.

Validation: The saved T4 run verifies the checkpoint, generates predictions on the bundled example, and computes metrics on all 307 validation images with no corrupt entries reported. The attached preview clearly separates input, reference annotations, and predictions and has a readable confidence key. The notebook reports local measurements without claiming paper parity. Training is out of scope.

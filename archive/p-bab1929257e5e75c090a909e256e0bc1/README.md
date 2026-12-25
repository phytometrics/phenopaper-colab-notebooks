# The Performances of Hyperspectral Sensors for Proximal Sensing of Nitrogen Levels in Wheat.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-bab1929257e5e75c090a909e256e0bc1) · [Current notebook](../../notebooks/p-bab1929257e5e75c090a909e256e0bc1.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-01

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Pre-processed leaf reflectance spectra (first 10 samples) for the three sensors

## Revision `fd3fbc4722ec`

[Reason and findings](../../reviews/records/p-bab1929257e5e75c090a909e256e0bc1/1404197f87210a94ae94d716ab394088477dd7de7faa46edb4309ccd4aa944a7-0e5c2905e5bd416f31c2edf6cf4a79e51681e00a96aab60d763474b879538853.json) · [Passed re-review](../../reviews/records/p-bab1929257e5e75c090a909e256e0bc1/fd3fbc4722ec0c6dd80c384ec28b04b2ece850f9723bb25a1eb46e224af2b194-fc02fc9ec02cb3824e0df6510b983162477222aa23ebdcd1ee37201dee33a469.json)

Clarifies the wheat reflectance workflow and shows measured and predicted nitrogen on matched axes, identifying the folds used for model selection.

Validation: The saved CPU run supports the declared FieldSpec 3 PLSR demonstration. It computes the bundled demo baseline, searches one to twenty components with seeded shuffled five-fold cross-validation, and reports pooled selection-fold metrics and coefficient extrema. The figures distinguish spectral inputs, laboratory references, and predictions. The scatter thumbnail labels the selection-fold score. No independent-test or paper-performance claim is made.

# ChronoRoot 2.0: An Open AI-Powered Platform for 2D Temporal Plant Phenotyping

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-ca7ab4f349f060f9c51e0a3ab1a29e14) · [Current notebook](../../notebooks/p-ca7ab4f349f060f9c51e0a3ab1a29e14.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-09

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Demo IR input (left) with this run&#x27;s predicted mask (center) and the authors&#x27; shipped Ensemble_color reference (right) for the same frame; author colormap.

## Revision `ff806bbde11b`

[Reason and findings](../../reviews/records/p-ca7ab4f349f060f9c51e0a3ab1a29e14/432349506db708346a6697c0fa2bbdd36b29604074c9fbc57231a9695f1b0d29-7add4234a049aed284803247bc81049680c3f14a349462a4779beb0d898643f8.json) · [Passed re-review](../../reviews/records/p-ca7ab4f349f060f9c51e0a3ab1a29e14/ff806bbde11b460f783dde4ae7bb957a4751efa54d5d748960196a0c5dc63d23-9f92e0c83710c3f33bf45cceb2e36fc9a29ba093590c3d926616ac21235bbe9b.json)

Adds matched close-ups and pixel scale bars to compare the prediction and reference on the demo sequence.

Validation: The saved T4 run completed fold-zero Arabidopsis inference and temporal post-processing on six early demo frames. The attached thumbnail distinguishes the input, new prediction, and shipped reference with matched close-ups and pixel scale bars. The tables report stronger agreement for seeds than for main roots and separate jointly absent classes. This is a demo comparison, not a ground-truth or paper performance result.

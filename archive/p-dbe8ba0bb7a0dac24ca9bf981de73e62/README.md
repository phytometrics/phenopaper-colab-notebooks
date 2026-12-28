# Characteristics of chlorophyll fluorescence in the light‐adapted state as indicators of plant leaf relative water content

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-dbe8ba0bb7a0dac24ca9bf981de73e62) · [Current notebook](../../notebooks/p-dbe8ba0bb7a0dac24ca9bf981de73e62.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-11-27

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Reproduced Figure 2 (Arabidopsis): NPQ, Y(II), PQ and Y(II)&#x27; versus RWC - author-embedded measurements with the ported OLS regression; computed R2/p match the paper-reported values.

## Revision `0f8b66f8f8ea`

[Reason and findings](../../reviews/records/p-dbe8ba0bb7a0dac24ca9bf981de73e62/1c3b3ace8d55f5e75c89765c7c2d33bdfbbc70e740f72d5d1eb3b7927ef17f76-753ad5e46d1121f0ef0fff01488d74977e37e38afc80271549ef8c807cbf9057.json) · [Passed re-review](../../reviews/records/p-dbe8ba0bb7a0dac24ca9bf981de73e62/0f8b66f8f8eaf4c0e27220bd1ce096ff6d5a5356e90986e6824df292c3fb7ea5-f0837f304ead48b23deeb7dd037efcf5fd3fe9da0a349ce779b595167eceff1d.json)

Displays computed p values and R squared alongside the reported precision or thresholds for eight fits. Clarifies that the pooled NPQ fits do not establish a significant linear association in either species.

Validation: The verified Colab run computed all eight pooled OLS fits from the pinned author data. R squared and p match the printed precision or thresholds in Results, Sample-to-sample NPQ variations, Formulation of ChlF-based indicators, and Testing applicability in spinach. The cell 16 thumbnail and cell 18 figure distinguish measurements from fits and show nonzero p values in scientific notation. This is not predictive validation.

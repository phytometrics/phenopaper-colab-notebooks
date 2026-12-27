# A deep learning-based toolkit for 3D nuclei segmentation and quantitative analysis in cellular and tissue context

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-f84d74d4cde3d6dd8559f857b44e97ae) · [Current notebook](../../notebooks/p-f84d74d4cde3d6dd8559f857b44e97ae.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-07

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Ovule 1135 crop: noisy H2B input, reference gold annotation (red) and StarDist-ResNet prediction (green) boundaries

## Revision `80edce47f375`

[Reason and findings](../../reviews/records/p-f84d74d4cde3d6dd8559f857b44e97ae/7cd31dab65bbf36c909baedb0c671b9a3df7284f5110fc3aef82855afb36b543-9e3ebfcbee2595fe31b2778cbee45dd6c4aef34e7981cbcd513a5ddf504da3b4.json) · [Passed re-review](../../reviews/records/p-f84d74d4cde3d6dd8559f857b44e97ae/80edce47f37535c4e47c027ef4a40ff48ad2b6ca439429ab4a42b397d2607ef2-e83125fc478111fa79cdb8785945d1d5e4e0898c6b29934b57048a169cb16c64.json)

Aligns the physical scales of the comparison panels and reports average precision for the validation crop.

Validation: The verified Colab CPU run loads the released weights, predicts 3D nuclei, and computes a mean AP of 0.3808 against the shipped gold labels on one validation crop. The preview and thumbnail distinguish raw input, annotation, and prediction on aligned physical scales. This is a crop-level result, not a reproduction of Table 1 or an independent verification of upstream code equivalence.

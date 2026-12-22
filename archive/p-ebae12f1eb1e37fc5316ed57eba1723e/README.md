# Domain‐independent adaptive histogram‐based features for pomegranate fruit and leaf diseases classification

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-ebae12f1eb1e37fc5316ed57eba1723e) · [Current notebook](../../notebooks/p-ebae12f1eb1e37fc5316ed57eba1723e.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-10-09

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Author test image dfs1.jpg (fruit-class1) with its computed normalized grey, B, G and R histograms (256 bins over &#91;0,1&#93;)

## Revision `03f86159feeb`

[Reason and findings](../../reviews/records/p-ebae12f1eb1e37fc5316ed57eba1723e/a8f70b8c1bc3ea20414e0d86013a2432dfd27a1fd55e7e9e100d50a2b34f8e7b-df8161b4525b3ce1977d299c5617310ffc0efb04642d2b07c3fcd9c1a3103756.json) · [Passed re-review](../../reviews/records/p-ebae12f1eb1e37fc5316ed57eba1723e/03f86159feebefc2936ac49e65cab038214ac75890e681e61445cdc032b98984-4b731184260ebf25deed0a90ca16137ade8a73aa36e64f18efd9444e50747845.json)

Documents weighted greyscale conversion, corrects bin labels and explains the limitations of comparing raw histogram counts across nine test images.

Validation: The fresh CPU run computes features from all nine pinned author test JPEGs. The input grid shows the full test set, the thumbnail correctly labels bin indices, and the bar chart caption warns that raw-count distances depend on pixel totals as well as histogram shape. The notebook correctly describes weighted greyscale and treats the workbook comparison as exploratory, not proof of feature parity. Classification training and performance are out of scope.

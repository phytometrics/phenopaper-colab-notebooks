# OpenEar: an ultra-affordable, high-throughput, and accurate maize ear phenotyping system.

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-fe5b7b0c511e3a6e2185295a6dd692ad) · [Current notebook](../../notebooks/p-fe5b7b0c511e3a6e2185295a6dd692ad.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-09-30

Source commit: `05dcdbf19515e71583818a9dfbcc06aea8db4512`

![Initial preview](initial-preview.png)

Kernel segmentation overlay from one author-provided maize video; one-sample demonstration.

## Revision `018c1219e00e`

[Reason and findings](../../reviews/records/p-fe5b7b0c511e3a6e2185295a6dd692ad/d833a7fc46eb30bdc4ae45dbffb8074dd699bdad9c2f3af14d4a051f1ce69de9-86262c85b5cb90a40be739f704132472650d39ebf2d3327a8b552676c7d2f18d.json) · [Passed re-review](../../reviews/records/p-fe5b7b0c511e3a6e2185295a6dd692ad/018c1219e00e0e7704aba8861441c613467cc1df2030aeecd826bed90236ba73-4b598cf4341e57d7b296c926e0f482315d70c3201a710147b5fcfb124a5cd7f2.json)

Clarifies the source and frame selection for the OpenEar sample video and distinguishes input frames from segmentation results.

Validation: The saved CPU run processes one author-provided video into a cylindrical projection and six ear views, computes ten traits from model predictions, and applies both CNN quality checks. The attached figures distinguish inputs from predictions, and the thumbnail shows the projection. This supports the adapted one-video workflow, not paper-level accuracy or exact upstream equivalence.

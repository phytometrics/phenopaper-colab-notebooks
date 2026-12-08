# An Open-Source Platform for Cultivation and Phenotyping of Growth, Photophysiology and Motility in Biofilm-Forming Diatoms

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-b21594f4a7da06a3a6ce6157ffe29e50) · [Current notebook](../../notebooks/p-b21594f4a7da06a3a6ce6157ffe29e50.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-08

Source commit: `dd625250cd9c75238cdfd0891775c63415e47273`

![Initial preview](initial-preview.png)

The paper&#x27;s four 3D-printed parts (supplementary STL files S1-S4) rendered in Colab from the SHA-256-verified supplementary ZIP.

## Revision `590821275aaa`

[Reason and findings](../../reviews/records/p-b21594f4a7da06a3a6ce6157ffe29e50/82ef9d7f0091b9acf6261aa1c92b169a5d0dca94ccb1a7a3d3a568fd9024232b-ab971ae084f515de7b5d22e8ceae3cefba186ab79af3f3bcc038e45417812233.json) · [Passed re-review](../../reviews/records/p-b21594f4a7da06a3a6ce6157ffe29e50/590821275aaae9bb05b5e6d105a9582d1d5771d0ea4b8672fdcd707fd153933a-34c40d4ba80d4847057b78953d86eea0d660c37b51f76c50d2e58bcb339499d1.json)

Verified every programmed index for both compiled sketches against a reference read from the original supplemental firmware. Corrected the S6 write-order and unwritten-index summaries and separated the categorical detail from the byte-verified overview thumbnail.

Validation: The fresh Colab run reports successful Arduino Uno builds for both unmodified sketches and exact agreement at all 512 programmed LED indices per sketch against references derived from the downloaded firmware. The revised S6 explanation identifies which writes win and which indices remain off. The supplied thumbnail shows the port output on a shared PWM scale, and the separate S6 detail distinguishes 0, 10, and 20 across the two blocks. The STL views are identified as author design inputs. This pass is limited to the firmware builds and programmed PWM values under an assumed layout; it does not verify physical light fields or claims in the unavailable Section 2.1 / Figure S1 passage.

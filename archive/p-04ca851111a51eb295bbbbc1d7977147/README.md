# Elapsed irrigation time improves morpho-kinematic classification of lettuce irrigation-stress histories

[Paper](https://phenopaper.smartbreed-plant-phenotyping-platform.com/papers/p-04ca851111a51eb295bbbbc1d7977147) · [Current notebook](../../notebooks/p-04ca851111a51eb295bbbbc1d7977147.ipynb) · [Initial notebook](initial.ipynb)

Initial validation date: 2026-12-10

Source commit: `567b47cd95a87d664d3ea3bf7c446deb5a473427`

![Initial preview](initial-preview.png)

Primary Task-H log-loss contrasts from the authors&#x27; pipeline rerun in Colab: adding elapsed irrigation time Δt (M0→MT) improves prediction, the nominal schedule alone (M0→MS) does not (95% cluster-bootstrap CIs)

## Revision `9e8b18daf832`

[Reason and findings](../../reviews/records/p-04ca851111a51eb295bbbbc1d7977147/a662b971ca5fe20270ec207177900eedcd8234a61d6e744cdba0dbedca3091f5-883f0fd2a02b46f9901ad5128baa39c5eb49a872b5f2dc4ea179e286814e170e.json) · [Passed re-review](../../reviews/records/p-04ca851111a51eb295bbbbc1d7977147/9e8b18daf832bbc1557230702cd0aee23303942e56ded81e5f79cdba366889d1-df36307665251c79b77e26e4cd4152f6670c8ed04ce4e5efc759349a90225e1e.json)

Reports the held-out baselines, split, seed, fit limits and bootstrap settings. Clarifies missing units and compares the rerun with the archived Task-H results.

Validation: The verified Colab rerun refits the primary Task-H models and matches the archived M0 to MT contrast mean and both confidence interval endpoints within one billionth. The saved outputs show the split, seed, fitting limits, bootstrap settings, and held-out baselines. Both input plots disclose undocumented units without clipping. Paper Section 3 was not supplied, so agreement is verified against the archive only.

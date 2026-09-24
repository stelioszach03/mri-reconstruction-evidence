# Historical MRI evidence report

Generated from eight hash-verified aggregate result files. This command does not rerun reconstruction or verify the original GPU execution.

The reported ± values below are slice standard deviations, not confidence intervals. Slice counts are not patient counts. No cross-run pairing or statistical significance is inferred.

## Projection results — 256 slices per run

Circular ROI: pixels outside the inscribed circle are zeroed before full-frame metric calculation.

| Run | Acceleration | PSNR ± SD (dB) | SSIM ± SD | Zero-filled PSNR | Mean PSNR difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| proj_4x | 4× | 40.031211 ± 2.467389 | 0.966777 ± 0.012216 | 28.638517 | 11.392694 |
| proj_8x | 8× | 37.745824 ± 2.465767 | 0.959840 ± 0.014399 | 26.280703 | 11.465121 |
| proj_24x | 24× | 29.574194 ± 2.792873 | 0.881054 ± 0.033671 | 20.787136 | 8.787057 |

## Other solver results — 64 slices per run

Circular ROI: pixels outside the inscribed circle are zeroed before full-frame metric calculation.

| Run | Acceleration | PSNR ± SD (dB) | SSIM ± SD | Zero-filled PSNR | Mean PSNR difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| baseline_8x | 8× | 35.150165 ± 1.993472 | 0.946107 ± 0.016313 | 26.133295 | 9.016870 |
| langevin_8x | 8× | 35.052412 ± 2.419955 | 0.945581 ± 0.018267 | 26.133295 | 8.919118 |
| ald_projection_8x | 8× | 36.722814 ± 2.268490 | 0.951456 ± 0.015673 | 26.133295 | 10.589519 |

## Exploratory projection probe — 64 slices

Circular ROI: pixels outside the inscribed circle are zeroed before full-frame metric calculation.

| Run | Acceleration | PSNR ± SD (dB) | SSIM ± SD | Zero-filled PSNR | Mean PSNR difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| probe | 8× | 37.923183 ± 2.396657 | 0.961344 ± 0.014418 | 26.133295 | 11.789888 |

## Exploratory go/no-go probe — 8 slices

Circular ROI: pixels outside the inscribed circle are zeroed before full-frame metric calculation.

| Run | Acceleration | PSNR ± SD (dB) | SSIM ± SD | Zero-filled PSNR | Mean PSNR difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| go_nogo | 8× | 38.251533 ± 2.687198 | 0.963371 ± 0.009809 | 26.374605 | 11.876928 |

## Evidence boundaries

- The 256-slice projection and 64-slice solver runs have different sample counts. They are not a paired four-method experiment.
- The separate 64-slice projection probe is preserved as exploratory evidence. Matching sample counts and zero-filled aggregates do not establish identical inputs, seeds, or settings.
- Mean differences versus zero filling are descriptive differences between aggregates from the same file. No per-slice uncertainty or confidence interval is recoverable from these summaries.
- GPU model, run timestamp, seed, input/checkpoint hash and frozen dependency versions were not captured in these result files. Current source/config hashes identify recovered files, not a proven historical execution environment.
- The local source permits either PIQ SSIM or a scikit-image fallback; the result files do not record which backend ran. Historical notes report PIQ. The backend cannot be independently resolved from these summaries.
- Later thesis uncertainty, adaptation, OASIS and domain-shift studies are document-supported only in this package. They are not added to these eight result files.
- No new experiment, clinical validation, calibrated failure probability, or original model-architecture contribution is claimed.

The CSV also includes full-frame metrics. See [the provenance audit](../docs/PROVENANCE.md) for the source and publication boundary.

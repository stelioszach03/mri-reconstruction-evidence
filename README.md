# MRI Reconstruction — Evidence Package

An inspectable companion to **Stelios Zacharioudakis's BSc work on score-based MRI reconstruction**: eight historical aggregate result files, checksums, reproducible CPU analysis and ensemble-diagnostic tools, plots, and an explicit source-license audit.

This package reproduces **tables and plots from recorded aggregates**. It does not rerun the MRI solver. The original solver port, medical images and pretrained weights are excluded while upstream redistribution boundaries remain unresolved.

![Recorded MRI results, with sample groups separated](artifacts/historical-results.png)

## Interactive companion

[Explore the comparison](https://stelioszach.com/lab/mri/) · [Reproduce the analysis](https://github.com/stelioszach03/stelioszach-portfolio/tree/main/research/lab/papers)

Explore how a change to an omitted Fourier coefficient affects reconstruction error while leaving every measurement unchanged. The separate thesis view transcribes six aggregate rows. The example uses synthetic arrays and never reruns a patient scan.

## Run locally

Python 3.9+; no API key, GPU, network call or third-party package is required for verification and tabulation.

```bash
python3 evidence.py verify
python3 evidence.py build --output build
python3 -m unittest discover -s tests -v
```

`build/results.csv` contains 16 rows: circular-ROI and full-frame metrics for each of eight runs. `build/report.md` explains the evidence boundary. `build/verification.json` records the checked input hashes. Tracked equivalents are in `artifacts/`.

Optional publication plots require Python 3.12+ and the pinned plotting dependencies:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-plot.txt
.venv/bin/python plot_results.py --output build
```

## Inspect your own reconstruction ensemble

The optional, independently implemented NumPy tool accepts real-valued reconstruction draws and a reference image. It measures ensemble spread, residual-filtered mean error and tie-aware spread/error association. It does **not** reconstruct an image or run the original learned prior.

```bash
python3 -m pip install -r requirements-diagnostics.txt
python3 ensemble_diagnostics.py --synthetic-demo --output build/synthetic-diagnostics.json
python3 ensemble_diagnostics.py --input your-arrays.npz --output build/your-diagnostics.json
```

The deliberately biased synthetic example demonstrates **zero spread with nonzero error**; it is not an MRI experiment. See [array formats, definitions and limitations](docs/ENSEMBLE_DIAGNOSTICS.md). Existing output files are not overwritten. The original eight historical metric files remain unchanged.

## What the records establish

| Recorded group | Runs | Slices per run | Scope |
| --- | ---: | ---: | --- |
| Projection solver | 3 | 256 | 4×, 8×, 24× undersampling |
| Other solver modes | 3 | 64 | Baseline, Langevin and Langevin projection at 8× |
| Projection probe | 1 | 64 | Exploratory 8× run |
| Go/no-go probe | 1 | 8 | Exploratory 8× run |

The three 256-slice projection summaries contain mean PSNR **40.031211 / 37.745824 / 29.574194 dB** at 4× / 8× / 24×. These are historical measurements, not fresh experiments. The 64-slice plain Langevin run records **35.052412 dB**; it remains visible rather than being removed for underperforming the expected comparison.

There is no verified patient-level split or pairing between run files. Do not treat 256 slices as 256 patients, mix the projection and ablation sample groups, or derive confidence intervals from these aggregate summaries. Historical input/checkpoint hashes, seeds, full runtime configuration and exact SSIM backend are missing. See [the generated report](artifacts/report.md).

## Research and contribution

The thesis studies a PyTorch reimplementation and extensions of a published score-based inverse-problem approach, including checkpoint conversion, uncertainty and domain shift. NCSN++ and the original pretrained prior are credited to their authors. This companion was assembled with AI-assisted engineering; it does not claim that all underlying model code was originally authored here.

- [BSc thesis, NKUA, September 2026](https://stelioszach.com/documents/zacharioudakis-bsc-thesis-2026.pdf).
- [Original method: Song, Shen, Xing and Ermon, ICLR 2022](https://openreview.net/forum?id=vaRCHVj0uGI).
- [Checkpoint conversion notes](docs/CHECKPOINT_CONVERSION.md), including missing verification artifacts.
- [Publication and provenance audit](docs/PROVENANCE.md), including StyleGAN2 and EMA transitive notices.
- [Exact public release boundary](docs/RELEASE_REVIEW.md).

Later uncertainty, adaptation and OASIS findings remain **thesis-reported** here; this release does not contain their raw experiment evidence or independently reproduce them. The experiments concern retrospective reconstruction, not a clinical system.

## License

The independent verification/analysis tools and new documentation in this package use the [MIT license](LICENSE). No license is granted here for excluded upstream code, imaging datasets, thesis PDF or model weights. Linking those resources does not relicense them.

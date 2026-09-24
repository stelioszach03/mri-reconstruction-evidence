# Independent ensemble diagnostics

This optional CPU module is a newly authored implementation of standard array statistics. It has no dependency on the private solver, converted checkpoint, upstream sampling implementation or medical dataset. Its purpose is to make one part of the research workflow inspectable and reusable without publishing excluded material. No historical thesis result is recalculated or replaced by this tool.

## Input contract

Use a NumPy NPZ containing only `draws`, `target`, and optionally `residuals`:

- `draws`: finite real numeric array shaped `(draws, images, height, width)`; at least two draws. A singleton channel axis `(draws, images, 1, height, width)` is also accepted.
- `target`: same image geometry, shaped `(images, height, width)` or `(images, 1, height, width)`.
- `residuals`: optional finite nonnegative array shaped `(draws, images)`, computed by the caller from their measurement model. The tool does not compute or verify those physical residuals.

No complex-valued arrays, object arrays, pickles, model weights, identifiers or additional keys are accepted. Convert complex data to an explicitly justified real representation before use; no implicit magnitude conversion is performed. The CLI checks ZIP payload size (64 MiB), numeric NPY headers and shape-to-payload consistency before loading. This is a local analysis utility, not an upload service or a sandbox for untrusted files.

```python
import numpy as np
# Illustrative arrays only, not MRI data.
np.savez("example.npz", draws=np.full((4, 1, 8, 8), .25),
         target=np.zeros((1, 8, 8)))
```

## Definitions

The unfiltered mean and population standard deviation use all draws. Optional residual selection retains residuals at most `median + 3*MAD + 0.02*median`, with at least the two lowest-residual draws retained per image. NumPy midpoint medians are used for even counts; ties in the fallback preserve input order. This is an explicit new diagnostic definition, **not numerical parity with the original PyTorch lower-median implementation**. The selection never uses the target image. Lower residual does not establish lower reconstruction error, and selection changes the distribution of retained draws.

MSE/MAE/PSNR are measured per image, with no clipping. Supply the real signal range through `--data-range` (default 1); an incorrect range changes PSNR. An exact match has `psnr_db: null` and `exact_match: true`, avoiding nonstandard JSON Infinity. The Python `image_errors` API optionally accepts a boolean region: only selected pixels enter the denominator. This differs from zero-filling outside a region and averaging a full frame. Do not compare those definitions as equivalent.

Pearson and Spearman correlations describe pixelwise ensemble spread versus absolute mean error. Spearman uses average ranks for ties. Constant signals have undefined correlation, represented as null. Correlation is not calibration, posterior validity or clinical usefulness. Identically biased draws demonstrate why zero spread need not mean zero error.

## Reproduce the smoke example

```bash
python3 -m pip install -r requirements-diagnostics.txt
python3 -m unittest discover -s tests -v
python3 ensemble_diagnostics.py --synthetic-demo --output build/synthetic-diagnostics.json
```

The committed `artifacts/synthetic-diagnostics.json` is clearly labeled synthetic and records its NumPy version. It contains no medical images, learned model result or clinical evidence. CI executes the optional diagnostic tests on supported Python versions alongside unchanged historical-evidence verification. Unit tests cover known analytic error values, ties, residual selection, masks, invalid arrays and bounded NPZ loading.

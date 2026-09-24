"""Independent CPU diagnostics for supplied real-valued reconstruction ensembles.

This module contains no reconstruction sampler, medical dataset or learned prior.
Ensemble spread is descriptive; it is not a calibrated posterior or clinical
confidence estimate. Historical thesis aggregates are never read or overwritten.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import zipfile

import numpy as np


def _real(value, name):
    array = np.asarray(value)
    if array.dtype.kind not in "fiu" or not array.size:
        raise ValueError(f"{name} must contain nonempty real numeric values")
    array = array.astype(np.float64, copy=False)
    if not np.isfinite(array).all():
        raise ValueError(f"{name} contains nonfinite values")
    return array


def _images(value, name):
    array = _real(value, name)
    if array.ndim == 4 and array.shape[1] == 1:
        array = array[:, 0]
    if array.ndim != 3:
        raise ValueError(f"{name} must have shape (images, height, width)")
    return array


def summarize_ensemble(draws, residuals=None, *, mad_scale=3.0, min_keep=2):
    """Population spread over supplied draws; optional residual-only selection.

    Median/MAD use NumPy's midpoint convention for even sample counts. This is
    a new explicit diagnostic definition, not a claim of numerical equivalence
    to the historical PyTorch lower-median filter. No ground truth is used to
    select samples. Lower measurement residual need not imply lower image error.
    """
    values = _real(draws, "draws")
    if values.ndim == 5 and values.shape[2] == 1:
        values = values[:, :, 0]
    if values.ndim != 4 or values.shape[0] < 2:
        raise ValueError("draws require at least two samples with shape (draws, images, height, width)")
    count, images = values.shape[:2]
    if type(min_keep) is not int or not 2 <= min_keep <= count:
        raise ValueError("min_keep must be an integer between two and the draw count")
    if not np.isfinite(mad_scale) or mad_scale < 0:
        raise ValueError("mad_scale must be finite and nonnegative")
    keep = np.ones((count, images), dtype=bool)
    if residuals is not None:
        errors = _real(residuals, "residuals")
        if errors.shape != (count, images) or (errors < 0).any():
            raise ValueError("residuals must be nonnegative and match (draws, images)")
        median = np.median(errors, axis=0)
        mad = np.median(np.abs(errors - median), axis=0)
        keep = errors <= median + mad_scale * mad + 0.02 * median
        for column in range(images):
            if keep[:, column].sum() < min_keep:
                keep[:, column] = False
                keep[np.argsort(errors[:, column], kind="stable")[:min_keep], column] = True
    selected = [values[keep[:, index], index] for index in range(images)]
    return {
        "mean": np.stack([x.mean(axis=0) for x in selected]),
        "spread": np.stack([x.std(axis=0, ddof=0) for x in selected]),
        "unfiltered_mean": values.mean(axis=0),
        "unfiltered_spread": values.std(axis=0, ddof=0),
        "kept": keep,
        "filter_applied": residuals is not None,
    }


def image_errors(prediction, target, *, data_range=1.0, region=None):
    """Per-image errors with no clipping; region selects pixels, not zero filling.

    A mathematically infinite PSNR is represented by null plus exact_match=true.
    This avoids nonstandard JSON Infinity without pretending the result is zero.
    """
    prediction, target = _images(prediction, "prediction"), _images(target, "target")
    if prediction.shape != target.shape:
        raise ValueError("prediction and target shapes differ")
    if not np.isfinite(data_range) or data_range <= 0:
        raise ValueError("data_range must be finite and positive")
    selection = np.ones(target.shape[1:], dtype=bool) if region is None else np.asarray(region)
    if selection.dtype != bool or selection.shape != target.shape[1:] or not selection.any():
        raise ValueError("region must be a nonempty boolean image-sized mask")
    output = []
    for predicted, expected in zip(prediction, target):
        delta = predicted[selection] - expected[selection]
        mse = float(np.mean(delta ** 2))
        output.append({"mse": mse, "mae": float(np.mean(np.abs(delta))),
                       "psnr_db": None if mse == 0 else float(10 * np.log10(data_range ** 2 / mse)),
                       "exact_match": mse == 0, "evaluated_pixels": int(selection.sum())})
    return output


def average_ranks(values):
    """One-based average ranks, including ties; no arbitrary argsort tie order."""
    values = _real(values, "rank values").ravel()
    order = np.argsort(values, kind="stable")
    ordered = values[order]
    starts = np.r_[0, np.flatnonzero(ordered[1:] != ordered[:-1]) + 1]
    ends = np.r_[starts[1:], len(values)]
    ranks = np.empty(len(values), dtype=np.float64)
    for start, end in zip(starts, ends):
        ranks[order[start:end]] = (start + 1 + end) / 2
    return ranks


def _correlation(left, right):
    left, right = left - left.mean(), right - right.mean()
    denominator = float(np.linalg.norm(left) * np.linalg.norm(right))
    if denominator == 0 or len(left) < 2:
        return None
    return float(np.clip(np.dot(left, right) / denominator, -1, 1))


def spread_error_association(mean, spread, target):
    """Descriptive association only; constant signals have undefined correlation."""
    mean, spread, target = (_images(x, n) for x, n in
                            ((mean, "mean"), (spread, "spread"), (target, "target")))
    if mean.shape != spread.shape or mean.shape != target.shape or (spread < 0).any():
        raise ValueError("Shapes must match and spread must be nonnegative")
    rows = []
    for prediction, uncertainty, truth in zip(mean, spread, target):
        error = np.abs(prediction - truth).ravel()
        uncertainty = uncertainty.ravel()
        rows.append({"pearson": _correlation(error, uncertainty),
                     "spearman": _correlation(average_ranks(error), average_ranks(uncertainty)),
                     "pixels": int(error.size)})
    return rows


def evaluate(draws, target, residuals=None, *, data_range=1.0):
    result = summarize_ensemble(draws, residuals)
    report = {
        "schema": "mri-ensemble-diagnostics-v1",
        "scope": "Diagnostics of supplied arrays; no sampler or new historical MRI evaluation",
        "filter_applied": result["filter_applied"],
        "retained_draws_per_image": result["kept"].sum(axis=0).tolist(),
        "mean_spread_per_image": result["spread"].mean(axis=(1, 2)).tolist(),
        "filtered_mean_errors": image_errors(result["mean"], target, data_range=data_range),
        "unfiltered_mean_errors": image_errors(result["unfiltered_mean"], target, data_range=data_range),
        "spread_error_association": spread_error_association(result["mean"], result["spread"], target),
        "interpretation": "Low spread does not imply low error. Residual filtering is a heuristic; correlation is not calibration, posterior validity or clinical usefulness.",
        "numpy_version": np.__version__,
    }
    # Fail rather than serialize overflow or undefined values as NaN/Infinity.
    json.dumps(report, allow_nan=False)
    return report


def load_arrays(path):
    """Read a bounded NPZ of numeric arrays only; never unpickle model/data objects."""
    allowed = {"draws.npy", "target.npy", "residuals.npy"}
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = [x.filename for x in entries]
        if (not {"draws.npy", "target.npy"}.issubset(names) or set(names) - allowed
                or len(set(names)) != len(names) or sum(x.file_size for x in entries) > 64 * 1024 ** 2):
            raise ValueError("NPZ must contain only draws, target and optional residuals, within 64 MiB")
        # Check NPY shape/dtype against the ZIP entry before NumPy allocates.
        # A tiny entry can otherwise advertise a huge shape in its header.
        for entry in entries:
            with archive.open(entry) as stream:
                version = np.lib.format.read_magic(stream)
                if version == (1, 0):
                    shape, _, dtype = np.lib.format.read_array_header_1_0(stream)
                elif version == (2, 0):
                    shape, _, dtype = np.lib.format.read_array_header_2_0(stream)
                else:
                    raise ValueError("Only NPY versions 1 and 2 are accepted")
                if (dtype.kind not in "fiu" or dtype.hasobject or not 1 <= len(shape) <= 5
                        or any(d <= 0 for d in shape)
                        or math.prod(shape) * dtype.itemsize != entry.file_size - stream.tell()):
                    raise ValueError("Array header does not match bounded numeric payload")
    with np.load(path, allow_pickle=False) as values:
        return {key: values[key] for key in values.files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path)
    group.add_argument("--synthetic-demo", action="store_true")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--data-range", type=float, default=1.0)
    args = parser.parse_args()
    if args.synthetic_demo:
        # Deliberate counterexample: identical biased draws have zero spread.
        arrays = {"draws": np.full((4, 1, 8, 8), 0.25), "target": np.zeros((1, 8, 8))}
    else:
        arrays = load_arrays(args.input)
    report = evaluate(**arrays, data_range=args.data_range)
    report["synthetic_demo"] = args.synthetic_demo
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()

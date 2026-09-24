"""Verify and tabulate historical aggregate MRI results; no model execution."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = ("projection_256", "ablation_64", "pilot_64", "pilot_8")
METRICS = ("ours", "ours_full", "zero_filled", "zero_filled_full")
SUMMARY_KEYS = {"psnr_mean", "psnr_std", "ssim_mean", "ssim_std", "n"}
TOP_KEYS = {"acceleration", "n_keep", "cs_solver", "ckpt", "device", *METRICS}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_path(root: Path, relative: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError("Artifact path must remain inside the package")
    path = root / candidate
    if path.is_symlink() or not path.is_file() or root.resolve() not in path.resolve().parents:
        raise ValueError("Artifact is missing or is not a regular package file")
    return path


def validate_metrics(data: dict, expected_n: int) -> None:
    if set(data) != TOP_KEYS:
        raise ValueError("Unexpected summary fields")
    if data["cs_solver"] not in {"projection", "baseline", "langevin", "langevin_projection"}:
        raise ValueError("Unknown solver")
    if data["device"] != "cuda" or data["ckpt"] != "checkpoints/brats_pt.pth":
        raise ValueError("Unrecognized historic metadata")
    if type(data["n_keep"]) is not int or data["n_keep"] <= 0:
        raise ValueError("Invalid acquired-column count")
    if data["acceleration"] not in {4.0, 8.0, 24.0} or data["acceleration"] * data["n_keep"] != 240:
        raise ValueError("Inconsistent acceleration")
    for name in METRICS:
        summary = data[name]
        if set(summary) != SUMMARY_KEYS or type(summary["n"]) is not int or summary["n"] != expected_n:
            raise ValueError("Unexpected metric schema or sample count")
        for key in SUMMARY_KEYS - {"n"}:
            value = summary[key]
            if type(value) not in (float, int) or not math.isfinite(value):
                raise ValueError("Metrics must be finite numbers")
            if key.endswith("_std") and value < 0:
                raise ValueError("Standard deviation must be non-negative")
        if not -1 <= summary["ssim_mean"] <= 1:
            raise ValueError("Invalid SSIM")


def load_evidence(root: Path = ROOT) -> tuple[dict, list[dict]]:
    manifest = json.loads((root / "data/manifest.json").read_text())
    rows = []
    seen = set()
    for item in manifest["runs"]:
        if item["id"] in seen or item["group"] not in GROUPS:
            raise ValueError("Duplicate run or unknown evidence group")
        seen.add(item["id"])
        expected_n = {"projection_256": 256, "ablation_64": 64, "pilot_64": 64, "pilot_8": 8}[item["group"]]
        path = safe_path(root, item["path"])
        if sha256(path) != item["sha256"]:
            raise ValueError("Artifact hash mismatch: " + item["id"])
        data = json.loads(path.read_text())
        validate_metrics(data, expected_n)
        for scope, output, baseline in (("circular_roi", "ours", "zero_filled"), ("full_frame", "ours_full", "zero_filled_full")):
            measured, zero = data[output], data[baseline]
            rows.append({
                "run": item["id"], "group": item["group"], "metric_scope": scope,
                "solver": data["cs_solver"], "acceleration": data["acceleration"], "n_slices": measured["n"],
                "psnr_mean": measured["psnr_mean"], "psnr_sd": measured["psnr_std"],
                "ssim_mean": measured["ssim_mean"], "ssim_sd": measured["ssim_std"],
                "zero_filled_psnr": zero["psnr_mean"], "zero_filled_ssim": zero["ssim_mean"],
                "mean_psnr_gain_db": measured["psnr_mean"] - zero["psnr_mean"],
                "source_sha256": item["sha256"],
            })
    if len(seen) != 8:
        raise ValueError("The historical inventory must contain all eight summaries")
    return manifest, rows


def csv_text(rows: list[dict]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def report_text(manifest: dict, rows: list[dict]) -> str:
    lines = ["# Historical MRI evidence report", "",
             "Generated from eight hash-verified aggregate result files. This command does not rerun reconstruction or verify the original GPU execution.", "",
             "The reported ± values below are slice standard deviations, not confidence intervals. Slice counts are not patient counts. No cross-run pairing or statistical significance is inferred.", ""]
    titles = {"projection_256": "Projection results — 256 slices per run", "ablation_64": "Other solver results — 64 slices per run", "pilot_64": "Exploratory projection probe — 64 slices", "pilot_8": "Exploratory go/no-go probe — 8 slices"}
    for group in GROUPS:
        lines.extend(["## " + titles[group], "", "Circular ROI: pixels outside the inscribed circle are zeroed before full-frame metric calculation.", "",
                      "| Run | Acceleration | PSNR ± SD (dB) | SSIM ± SD | Zero-filled PSNR | Mean PSNR difference |",
                      "| --- | ---: | ---: | ---: | ---: | ---: |"])
        for row in sorted(rows, key=lambda row: (row["acceleration"], row["solver"], row["run"])):
            if row["group"] == group and row["metric_scope"] == "circular_roi":
                lines.append(f'| {row["run"]} | {row["acceleration"]:g}× | {row["psnr_mean"]:.6f} ± {row["psnr_sd"]:.6f} | {row["ssim_mean"]:.6f} ± {row["ssim_sd"]:.6f} | {row["zero_filled_psnr"]:.6f} | {row["mean_psnr_gain_db"]:.6f} |')
        lines.append("")
    lines.extend(["## Evidence boundaries", "",
                  "- The 256-slice projection and 64-slice solver runs have different sample counts. They are not a paired four-method experiment.",
                  "- The separate 64-slice projection probe is preserved as exploratory evidence. Matching sample counts and zero-filled aggregates do not establish identical inputs, seeds, or settings.",
                  "- Mean differences versus zero filling are descriptive differences between aggregates from the same file. No per-slice uncertainty or confidence interval is recoverable from these summaries.",
                  "- GPU model, run timestamp, seed, input/checkpoint hash and frozen dependency versions were not captured in these result files. Current source/config hashes identify recovered files, not a proven historical execution environment.",
                  "- The local source permits either PIQ SSIM or a scikit-image fallback; the result files do not record which backend ran. Historical notes report PIQ. The backend cannot be independently resolved from these summaries.",
                  "- Later thesis uncertainty, adaptation, OASIS and domain-shift studies are document-supported only in this package. They are not added to these eight result files.",
                  "- No new experiment, clinical validation, calibrated failure probability, or original model-architecture contribution is claimed.", "",
                  "The CSV also includes full-frame metrics. See [the provenance audit](../docs/PROVENANCE.md) for the source and publication boundary.", ""])
    return "\n".join(lines)


def build(root: Path, output: Path) -> None:
    manifest, rows = load_evidence(root)
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.csv").write_text(csv_text(rows), encoding="utf-8")
    (output / "report.md").write_text(report_text(manifest, rows), encoding="utf-8")
    (output / "verification.json").write_text(json.dumps({
        "format_version": 1, "verified_result_files": len(manifest["runs"]),
        "csv_rows": len(rows), "new_model_runs": 0,
        "manifest_sha256": sha256(root / "data/manifest.json"),
        "result_hashes": {item["id"]: item["sha256"] for item in manifest["runs"]},
    }, indent=2, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("verify", "build"))
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    manifest, rows = load_evidence()
    if args.command == "build":
        build(ROOT, args.output)
    print(f'Verified {len(manifest["runs"])} aggregate files / {len(rows)} metric rows; no model execution.')


if __name__ == "__main__":
    main()

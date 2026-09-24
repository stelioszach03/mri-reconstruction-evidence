"""Plot recorded aggregates; this script performs no reconstruction."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from evidence import ROOT, load_evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts")
    args = parser.parse_args()
    _, rows = load_evidence()
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.hashsalt": "mri-evidence-v1"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.6))
    colors = ("#174f72", "#a6b8c4")
    for y, group in enumerate(("projection_256", "ablation_64")):
        subset = [r for r in rows if r["group"] == group and r["metric_scope"] == "circular_roi"]
        subset.sort(key=lambda r: r["acceleration"] if group == "projection_256" else r["solver"])
        labels = [f'{r["acceleration"]:g}×' for r in subset] if y == 0 else ["Baseline", "Langevin", "Langevin\nprojection"]
        for x, metric in enumerate(("psnr", "ssim")):
            ax = axes[y, x]
            ax.errorbar(range(len(subset)), [r[metric + "_mean"] for r in subset], yerr=[r[metric + "_sd"] for r in subset], fmt="o", capsize=5, color=colors[0], markersize=7, label="Reconstruction ± slice SD")
            ax.scatter(range(len(subset)), [r["zero_filled_" + metric] for r in subset], marker="s", color=colors[1], label="Zero-filled mean", zorder=3)
            ax.set_xticks(range(len(labels)), labels)
            ax.set_xlim(-0.5, len(labels) - 0.5)
            ax.set_ylabel("PSNR (dB)" if metric == "psnr" else "SSIM")
            ax.set_title(("Projection · 256 slices/run" if y == 0 else "Other solvers · 64 slices/run · 8×") + (" · PSNR" if x == 0 else " · SSIM"), loc="left", fontsize=11, fontweight="bold")
            ax.grid(axis="y", alpha=0.2)
            ax.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.927), ncol=2, frameon=False)
    fig.suptitle("Historical MRI reconstruction evidence", x=0.075, ha="left", fontsize=19, fontweight="bold", y=0.985)
    fig.text(0.075, 0.942, "Recorded circular-ROI aggregates · no new model runs", color="#52616b", fontsize=11)
    fig.text(0.075, 0.055, "Error bars show slice standard deviations, not confidence intervals. The two rows use different sample counts.", fontsize=9)
    fig.text(0.075, 0.029, "Cross-run pairing is unverified; exploratory probes remain in the data/report and are excluded from this figure.", fontsize=9)
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.835, wspace=0.24, hspace=0.48)
    args.output.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output / "historical-results.png", dpi=180, metadata={"Software": "MRI evidence package"})
    fig.savefig(args.output / "historical-results.svg", metadata={"Date": None, "Creator": "MRI evidence package"})
    plt.close(fig)


if __name__ == "__main__":
    main()

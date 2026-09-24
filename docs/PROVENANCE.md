# Source and publication audit

Audit date: 24 September 2026 UTC. This is a technical provenance inventory and release boundary, not a legal clearance of the original solver.

## Included evidence

`data/metrics/*.json` contains all eight historical aggregate summaries located under `outputs/runpod/*/metrics.json` in the author's local source tree. They are copied byte-for-byte, including both exploratory probes. Each has a relative source locator and SHA-256 in `data/manifest.json`. There are no images, per-patient records, subject identifiers or checkpoint bytes in these files.

Recovered source was based on commit `e7cf6331ee6d75241b33c2a7266cfa9b5353022e` plus an already modified worktree. That is **not established as the commit used for the historical GPU runs**. The original directory was only read. Config/evaluation/conversion hashes are listed in `data/recovered-source-hashes.json`; those source files are not distributed in this package.

The metric file key `ours` is preserved for byte identity. It identifies the reconstruction output in the original harness, not authorship of a new architecture. The analyst-facing CSV instead uses neutral metric names.

## Upstream checks and decisions

The GitHub API recursive tree and license files were checked at exact commits. `data/upstream-audit.json` records URLs and content hashes. Current default heads for the first two repositories match the pins below.

| Component of the excluded solver | Primary evidence | Decision |
| --- | --- | --- |
| Inverse-problem solver, Fourier transform and dataset ports | [`score_inverse_problems` at `b56e383`](https://github.com/yang-song/score_inverse_problems/tree/b56e3836b9d7e6a26d41d366203b8e56a6bb5d0b): recursive tree contains no LICENSE/COPYING/NOTICE; the identified port sources have no license header | Do not distribute these ports or assign another repository's Apache license. Written permission or a separately provenance-reviewed implementation is still needed. |
| Score-SDE model/sampling components | [`score_sde_pytorch` Apache-2.0 license at `cb1f359`](https://github.com/yang-song/score_sde_pytorch/blob/cb1f359f4aadf0ff9a5e122fe8fffc9451fd6e44/LICENSE) and retained Google Research file notices | A root Apache license does not resolve all transitive components. No code from this repository is included here. |
| Upsampling/downsampling layers | [Pinned source explicitly credits StyleGAN2](https://github.com/yang-song/score_sde_pytorch/blob/cb1f359f4aadf0ff9a5e122fe8fffc9451fd6e44/models/up_or_down_sampling.py); [NVIDIA StyleGAN2 license](https://github.com/NVlabs/stylegan2/blob/bf0fe0baba9fc7039eae0cac575c1778be1ce3e3/LICENSE.txt) requires license/notice retention and includes a noncommercial research/evaluation use limitation | Keep excluded. Do not label the complete solver permissive or commercially reusable merely because its parent repository has Apache-2.0. |
| Native `upfirdn2d` fallback | Local header identifies the [Score-SDE op implementation](https://github.com/yang-song/score_sde_pytorch/blob/cb1f359f4aadf0ff9a5e122fe8fffc9451fd6e44/op/upfirdn2d.py); related [rosinality implementation](https://github.com/rosinality/stylegan2-pytorch/blob/bef283a1c24087da704d16c30abc8e36e63efa0e/op/upfirdn2d.py) has [MIT](https://github.com/rosinality/stylegan2-pytorch/blob/bef283a1c24087da704d16c30abc8e36e63efa0e/LICENSE) and separate [NVIDIA](https://github.com/rosinality/stylegan2-pytorch/blob/bef283a1c24087da704d16c30abc8e36e63efa0e/LICENSE-NVIDIA) repository notices | Exact transitive file ancestry is not pinned by the local header. Exclude rather than infer a permissive-only grant. CPU/CUDA numerical equivalence was not tested during this audit. |
| EMA utility | [Pinned EMA header](https://github.com/yang-song/score_sde_pytorch/blob/cb1f359f4aadf0ff9a5e122fe8fffc9451fd6e44/models/ema.py) credits Fadel and TensorFlow. [Fadel MIT license at historical snapshot `a3edfae`](https://github.com/fadel/pytorch_ema/blob/a3edfae103d79d49ad51aea2cdd0a3dba37d6403/LICENSE); also MIT at current `55cf10b`. [TensorFlow r1.13 source](https://github.com/tensorflow/tensorflow/blob/04256c89d8783c5cfd7e550f9512e9478beb6454/tensorflow/python/training/moving_averages.py) carries Apache-2.0 | For any future source release, preserve Fadel's copyright/permission notice and applicable TensorFlow/Apache notices. The local header does not identify an exact Fadel import commit. EMA code is excluded here. |
| Data and pretrained weights | Upstream links a shared Drive folder; separate redistribution terms were not established in this audit | No downloads, rehosting or bundles. |

This audit resolves the **release decision**: distribute the independent evidence companion, keep the original port private. It does not claim to have resolved the missing upstream permission itself.

## Metric and configuration caveats

The recovered evaluation source computes slice means and population standard deviations (`ddof=0`). Circular ROI means zeroing pixels outside the inscribed circle, then computing over the full image. It supports PIQ SSIM and a scikit-image fallback. Historical notes report PIQ, but the raw files do not record the backend. The evidence tool validates and tabulates the already recorded numbers; it does not silently choose a backend to recompute them.

Configuration values documented in the recovered source are exported to `data/config-observations.json`. They are source observations, not certified per-run settings. Seeds, hardware model, dataset and checkpoint hashes and runtime package versions remain unknown for these files. Do not fill those gaps from a modern environment or a default argument.

## Thesis separation

The linked BSc thesis is dated September 2026. Its title and public PDF checksum are recorded in `data/manifest.json`; the PDF is not bundled. The 256-slice reconstruction table is supported by the early aggregate files. Later uncertainty/domain-shift/adaptation findings and reported 473-tensor checkpoint alignment do not have their own raw evidence in this package. They remain thesis-reported, with no new independent validation claim.

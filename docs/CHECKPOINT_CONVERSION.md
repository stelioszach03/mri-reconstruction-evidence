# Checkpoint conversion: documented recipe and verification boundary

The excluded local converter adapts the upstream Flax/JAX NCSN++ checkpoint named `checkpoint_26` to the local PyTorch model. The thesis and historical notes report a match of 473 parameter tensors. This release has not rerun conversion, and it does not contain a signed mapping log, original/converted checkpoint checksum, source weights or converted weights.

The inspected converter uses semantic module-class counters rather than blindly zipping two parameter lists. Its intended tensor layout mappings are:

| Parameter | Source layout | Destination layout |
| --- | --- | --- |
| Convolution weight | height × width × input × output | output × input × height × width |
| Dense weight | input × output | output × input |
| GroupNorm scale/bias | singleton spatial axes × channels | channels |
| NIN, biases and Fourier embedding parameters | Corresponding keyed arrays | Matching keyed arrays |

EMA parameters are preferred; the converter contains a fallback to optimizer target parameters when the EMA field is absent. A future controlled conversion should fail closed when the requested EMA field is missing instead of silently changing the evaluation prior. `sigmas` is rebuilt from configuration. Reconstructed buffers therefore need verification too.

The source performs per-parameter shape checks, rejects unused Flax leaves and loads with strict state-dictionary matching. These are useful structural checks. Equal shapes and a matching count alone do not establish numerical equivalence of two model forward passes.

Before a future reproducible solver release, capture:

1. Redistribution permission and acquisition terms for source code and weights.
2. Source and destination checkpoint SHA-256, exact model configuration, dependency lock and source commit.
3. Explicit EMA field selection; no unreported fallback; no unused keys on either side.
4. A complete machine-readable mapping (source path, destination path, shapes, transform) and buffer report.
5. JAX-versus-PyTorch forward outputs on fixed licensed/synthetic inputs and fixed noise levels, with declared absolute/relative tolerances, devices and dtypes.
6. Operator and reconstruction smoke checks plus an immutable run manifest.

These are **remaining validation steps**, not completed results. The converter itself stays excluded because it imports the withheld model/solver package. This package's CPU test suite validates artifact handling, not checkpoint equivalence or MRI reconstruction quality.

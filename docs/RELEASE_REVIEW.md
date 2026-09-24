# Release review

The public candidate contains independent analysis code, aggregate numeric summaries, newly written documentation, independent array diagnostics and generated charts. It has no dependency on the withheld solver directory. `release-manifest.json` is the exact file allowlist with SHA-256 checksums; it excludes itself to avoid a self-referential hash.

```bash
python3 release.py
python3 evidence.py verify
python3 -m unittest discover -s tests -v
```

The release verifier rejects additional files, changed hashes and symlinks, and scans known GitHub/OpenRouter/RunPod/private-key credential patterns. An automated pattern scan does not prove that arbitrary secrets are absent; the allowlist and manual artifact review provide the principal publication boundary.

Included file classes:

- `evidence.py`, `plot_results.py`, `ensemble_diagnostics.py`, `release.py`, `tests/`: independently written artifact verification, tabulation, plotting and tests.
- `data/metrics/`: eight byte-identical **aggregate-only** JSON files. No per-slice arrays, subject names or images.
- `data/`: manifest, recovered-source hashes, declarative config observations and upstream-license source links/hashes. Source/config files themselves are excluded.
- `artifacts/`: reproducible report, CSV, verification receipt, and generated numeric PNG/SVG charts.
- `docs/`, `README.md`, `LICENSE`, requirements and CI: new documentation and tooling for this bounded package.

Excluded entirely: original solver/model/dataset port code; original README claims; medical images; raw or derived patient datasets; checkpoints; thesis PDF; archived licenses/source snapshots from the private audit; credentials; local absolute filesystem paths; original Git history; private package environments.

Validation performed during preparation:

- Historical CPU tests pass, covering complete sample-group separation, finite/range validation, count/schema checks, path escape, tamper detection, deterministic report generation and rejection of unexpected/missing release files and symlinks.
- Reports regenerate byte-identically without installing dependencies.
- A clean Python 3.9 virtual environment passes the same suite; Python 3.12 is also checked.
- PNG/SVG figure generated with the pinned plotting environment; PNG visually inspected for labels, uncertainty notation and separated sample groups.
- All eight included metrics files match the original hashes; no GPU experiment was started.

Version 0.2 adds the independent NumPy diagnostic tool, its clearly labeled synthetic counterexample, input contract and tests. It adds no MRI experiment, source port, dataset or checkpoint. The eight historical JSON inputs and historical report/figures are byte-identical to version 0.1. The public repository is https://github.com/stelioszach03/mri-reconstruction-evidence. The release manifest remains the exact reviewed boundary.

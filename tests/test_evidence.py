import copy
import json
import tempfile
import unittest
from pathlib import Path

import evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.manifest, self.rows = evidence.load_evidence()
        self.record = json.loads((evidence.ROOT / self.manifest["runs"][0]["path"]).read_text())
        self.n = self.record["ours"]["n"]

    def test_complete_inventory_is_separated(self):
        self.assertEqual(len(self.rows), 16)
        counts = {group: len([r for r in self.rows if r["group"] == group]) for group in evidence.GROUPS}
        self.assertEqual(counts, {"projection_256": 6, "ablation_64": 6, "pilot_64": 2, "pilot_8": 2})

    def test_rejects_nonfinite_metrics(self):
        for value in (float("nan"), float("inf"), "40", True):
            record = copy.deepcopy(self.record)
            record["ours"]["psnr_mean"] = value
            with self.assertRaises(ValueError):
                evidence.validate_metrics(record, self.n)

    def test_rejects_mismatched_counts_and_extra_fields(self):
        for field in ("count", "identifier"):
            record = copy.deepcopy(self.record)
            if field == "count":
                record["zero_filled"]["n"] += 1
            else:
                record["patient_id"] = "disallowed"
            with self.assertRaises(ValueError):
                evidence.validate_metrics(record, self.n)

    def test_rejects_invalid_metric_ranges(self):
        for field, value in (("ssim_mean", 2), ("psnr_std", -1)):
            record = copy.deepcopy(self.record)
            record["ours"][field] = value
            with self.assertRaises(ValueError):
                evidence.validate_metrics(record, self.n)

    def test_rejects_path_escape(self):
        for path in ("../README.md", "/etc/passwd"):
            with self.assertRaises(ValueError):
                evidence.safe_path(evidence.ROOT, path)

    def test_hash_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            manifest = copy.deepcopy(self.manifest)
            item = manifest["runs"][0]
            item["path"] = "data/tampered.json"
            (root / item["path"]).write_text(json.dumps(self.record) + " ")
            (root / "data/manifest.json").write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evidence.load_evidence(root)

    def test_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder) / "a", Path(folder) / "b"
            evidence.build(evidence.ROOT, first)
            evidence.build(evidence.ROOT, second)
            self.assertEqual({p.name: p.read_bytes() for p in first.iterdir()}, {p.name: p.read_bytes() for p in second.iterdir()})

    def test_within_run_gain_only_and_thesis_excluded(self):
        row = next(r for r in self.rows if r["run"] == "proj_8x" and r["metric_scope"] == "circular_roi")
        self.assertAlmostEqual(row["mean_psnr_gain_db"], 37.74582380754269 - 26.28070287631025)
        text = evidence.report_text(self.manifest, self.rows)
        self.assertIn("not a paired four-method experiment", text)
        self.assertIn("document-supported only", text)


if __name__ == "__main__":
    unittest.main()

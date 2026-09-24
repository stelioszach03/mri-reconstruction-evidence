import json
from pathlib import Path
import tempfile
import unittest

try:
    import numpy as np
    import ensemble_diagnostics as diagnostics
except ImportError:
    np = None


@unittest.skipIf(np is None, "Install requirements-diagnostics.txt for optional array diagnostics")
class EnsembleDiagnosticsTests(unittest.TestCase):
    def test_zero_spread_does_not_mean_zero_error(self):
        report = diagnostics.evaluate(np.full((4, 1, 8, 8), .25), np.zeros((1, 8, 8)))
        self.assertEqual(report["mean_spread_per_image"], [0.0])
        self.assertEqual(report["filtered_mean_errors"][0]["mae"], .25)
        self.assertIsNone(report["spread_error_association"][0]["spearman"])
        json.dumps(report, allow_nan=False)

    def test_known_error_and_exact_match(self):
        expected = np.zeros((2, 3, 3)); prediction = expected.copy(); prediction[1] = .1
        result = diagnostics.image_errors(prediction, expected)
        self.assertTrue(result[0]["exact_match"])
        self.assertIsNone(result[0]["psnr_db"])
        self.assertAlmostEqual(result[1]["psnr_db"], 20)

    def test_roi_is_selected_pixels_not_zero_padding(self):
        expected = np.zeros((1, 2, 2)); prediction = np.ones_like(expected)
        result = diagnostics.image_errors(prediction, expected, region=np.array([[True, False], [False, False]]))
        self.assertEqual(result[0]["mse"], 1)
        self.assertEqual(result[0]["evaluated_pixels"], 1)

    def test_residual_filter_and_population_spread(self):
        result = diagnostics.summarize_ensemble(np.array([0, .1, .2, 100]).reshape(4, 1, 1, 1), np.array([.01, .02, .02, 1]).reshape(4, 1))
        self.assertEqual(result["kept"].ravel().tolist(), [True, True, True, False])
        self.assertAlmostEqual(result["mean"].item(), .1)
        self.assertAlmostEqual(result["spread"].item(), np.std([0, .1, .2], ddof=0))

    def test_filter_minimum_and_invalid_residuals(self):
        draws = np.arange(4).reshape(4, 1, 1, 1)
        result = diagnostics.summarize_ensemble(draws, np.array([0, 1, 2, 100]).reshape(4, 1), mad_scale=0, min_keep=3)
        self.assertEqual(int(result["kept"].sum()), 3)
        with self.assertRaises(ValueError): diagnostics.summarize_ensemble(draws, np.array([-1, 1, 2, 3]).reshape(4, 1))
        with self.assertRaises(ValueError): diagnostics.summarize_ensemble(draws, min_keep=5)

    def test_ties_have_average_ranks(self):
        np.testing.assert_array_equal(diagnostics.average_ranks([10, 10, 20, 30]), [1.5, 1.5, 3, 4])
        a = np.array([1, 1, 2, 3]).reshape(1, 2, 2)
        b = np.array([1, 2, 2, 3]).reshape(1, 2, 2)
        result = diagnostics.spread_error_association(a, b, np.zeros_like(a))
        self.assertAlmostEqual(result[0]["spearman"], 5 / 6)

    def test_reject_nonfinite_complex_and_shape_errors(self):
        for value in (np.full((2, 1, 2, 2), np.nan), np.ones((2, 1, 2, 2), dtype=complex), np.ones((1, 1, 2, 2))):
            with self.assertRaises(ValueError): diagnostics.summarize_ensemble(value)
        with self.assertRaises(ValueError): diagnostics.image_errors(np.zeros((1, 2, 2)), np.zeros((2, 2, 2)))
        with self.assertRaises(ValueError): diagnostics.image_errors(np.zeros((1, 2, 2)), np.zeros((1, 2, 2)), data_range=0)

    def test_channel_axis_supported_without_dropping_extra_channels(self):
        out = diagnostics.summarize_ensemble(np.zeros((3, 2, 1, 4, 4)))
        self.assertEqual(out["mean"].shape, (2, 4, 4))
        with self.assertRaises(ValueError): diagnostics.summarize_ensemble(np.zeros((3, 2, 2, 4, 4)))

    def test_npz_rejects_objects_and_unexpected_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "inputs.npz"
            np.savez(path, draws=np.zeros((2, 1, 2, 2)), target=np.zeros((1, 2, 2)))
            self.assertEqual(set(diagnostics.load_arrays(path)), {"draws", "target"})
            np.savez(path, draws=np.array([object()], dtype=object), target=np.zeros((1, 2, 2)))
            with self.assertRaises(ValueError): diagnostics.load_arrays(path)
            np.savez(path, draws=np.zeros((2, 1, 2, 2)), target=np.zeros((1, 2, 2)), private_ids=np.array(["not-published"]))
            with self.assertRaises(ValueError): diagnostics.load_arrays(path)


if __name__ == "__main__":
    unittest.main()

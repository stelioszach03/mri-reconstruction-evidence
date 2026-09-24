import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import release


class ReleaseTests(unittest.TestCase):
    def fixture(self, root):
        content = b"aggregate evidence only\n"
        (root / "README.md").write_bytes(content)
        (root / "release-manifest.json").write_text(json.dumps({"files": [{"path": "README.md", "sha256": hashlib.sha256(content).hexdigest()}]}))

    def test_extra_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.fixture(root)
            self.assertEqual(release.verify(root), 1)
            (root / "private-source.py").write_text("excluded source")
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                release.verify(root)

    def test_changed_and_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.fixture(root)
            (root / "README.md").write_text("changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                release.verify(root)
            (root / "README.md").unlink()
            with self.assertRaisesRegex(ValueError, "Missing"):
                release.verify(root)

    def test_symlinks_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.fixture(root)
            (root / "linked.md").symlink_to(root / "README.md")
            with self.assertRaisesRegex(ValueError, "Symlink"):
                release.verify(root)


if __name__ == "__main__":
    unittest.main()

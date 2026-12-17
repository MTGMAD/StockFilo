"""Exercise the release gate: incomplete or mixed artifacts must never ship."""

import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("release", Path(__file__).with_name("check-release.py"))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "input"
        self.source.mkdir()
        self.output = self.root / "output"
        for suffix in release.PACKAGE_SUFFIXES:
            # Nested folders match upload-artifact/download-artifact output.
            directory = self.source / suffix[1:]
            directory.mkdir()
            (directory / f"Stockfolio_0.1.14{suffix}").write_bytes(b"package contents")

    def assemble(self):
        release.assemble_assets(self.source, self.output, "0.1.14")

    def test_complete_release_has_all_packages_and_matching_checksums(self):
        self.assemble()
        checksums = (self.output / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(checksums), 8)
        self.assertEqual(len(list(self.output.iterdir())), 9)
        for line in checksums:
            digest, name = line.split("  ")
            self.assertEqual(digest, hashlib.sha256((self.output / name).read_bytes()).hexdigest())

    def test_missing_platform_rejected_before_output(self):
        next(self.source.rglob("*.flatpak")).unlink()
        with self.assertRaisesRegex(ValueError, "exactly one .flatpak"):
            self.assemble()
        self.assertFalse(self.output.exists())

    def test_duplicate_package_rejected(self):
        (self.source / "extra_0.1.14.exe").write_bytes(b"other executable")
        with self.assertRaisesRegex(ValueError, "exactly one .exe"):
            self.assemble()

    def test_mixed_versions_rejected(self):
        path = next(self.source.rglob("*.msi"))
        path.rename(path.with_name("Stockfolio_0.1.13.msi"))
        with self.assertRaisesRegex(ValueError, "wrong version"):
            self.assemble()

    def test_empty_package_rejected(self):
        next(self.source.rglob("*.dmg")).write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Empty package"):
            self.assemble()

    def test_version_prefix_is_not_a_match(self):
        path = next(self.source.rglob("*.msi"))
        path.rename(path.with_name("Stockfolio_0.1.140.msi"))
        with self.assertRaisesRegex(ValueError, "wrong version"):
            self.assemble()

    def test_unexpected_download_rejected(self):
        (self.source / "portable.zip").write_bytes(b"unexpected")
        with self.assertRaisesRegex(ValueError, "Unexpected files"):
            self.assemble()

    def test_previous_output_rejected(self):
        self.output.mkdir()
        (self.output / "old.exe").write_bytes(b"old")
        with self.assertRaisesRegex(ValueError, "must be empty"):
            self.assemble()

    def test_wrong_release_tag_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not match version"):
            release.check_metadata(ref="refs/tags/v0.1.13")


if __name__ == "__main__":
    unittest.main()

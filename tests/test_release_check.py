"""Only artificial inputs. No live index, credentials, photos or database."""
import io
import unittest
from PIL import Image, PngImagePlugin

from tools.release_check import APP, PRIVATE, QA, check_content, index_entries, validate_paths


class PrivacyTests(unittest.TestCase):
    def test_index_requires_regular_resolved_entries(self):
        entry = b"100644 " + b"a" * 40 + b" 0\tREADME.md\0"
        self.assertEqual(index_entries(entry), {"README.md": "a" * 40})
        for bad in (entry * 2, entry.replace(b" 0\t", b" 2\t"),
                    entry.replace(b"100644", b"120000"), entry.replace(b"100644", b"160000")):
            with self.assertRaises(SystemExit):
                index_entries(bad)

    def test_complete_index_rejects_extras_and_omissions(self):
        release = APP | QA
        validate_paths(release, release)
        for extra in ("Images_GUI/old.png", ".release-review/qa/.env", "docs/screenshots/new.png"):
            with self.assertRaises(SystemExit):
                validate_paths(release | {extra}, release)
        with self.assertRaises(SystemExit):
            validate_paths(release - {"camera.py"}, release)

    def test_block_private_and_legacy_paths(self):
        self.assertFalse(APP & QA)
        for path in (*PRIVATE, "Dump20221202.sql", "attendance.csv", "clf.xml"):
            with self.assertRaises(SystemExit):
                validate_paths(APP | {path}, APP)

    def test_reject_partial_or_mixed_commit(self):
        validate_paths(QA, QA)
        for group in (QA - {"README.md"}, QA | APP):
            with self.assertRaises(SystemExit):
                validate_paths(group, QA)

    def test_reject_literal_credentials(self):
        for code in (b"db.connect(password='fixture')", b"if self.txtpwd.get() == 'fixture': pass",
                     b"DB_PASSWORD=" + b"fixture"):
            with self.assertRaises(ValueError):
                check_content("example.py", code)
        check_content("example.py", b"db.connect(**settings)")

    def test_reject_png_text(self):
        buffer = io.BytesIO()
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("Comment", "test")
        Image.new("RGB", (1, 1)).save(buffer, format="PNG", pnginfo=metadata)
        with self.assertRaises(ValueError):
            check_content("example.png", buffer.getvalue())

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf


SCRIPT = Path(__file__).with_name("splitter.py")


class SplitterTests(unittest.TestCase):
    script = SCRIPT

    def test_invalid_pattern_is_a_usage_error(self):
        for pattern in ("[", "Lesson [0-9]+", r"Lesson (\d+)(.*)"):
            with self.subTest(pattern=pattern):
                result = subprocess.run(
                    [sys.executable, str(self.script), "missing.pdf", "--footer-regex", pattern],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)

    def test_list_and_export_preserve_section_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "book.pdf"
            output = root / "sections"
            with pymupdf.open() as doc:
                for text in ("Cover", "LESSON 1 First", "Continuation", "LESSON 2 Second"):
                    doc.new_page().insert_text((72, 72), text)
                doc.save(source)
            command = [sys.executable, str(self.script), str(source), "--out", str(output)]
            listed = subprocess.run(command + ["--list"], capture_output=True, text=True)
            self.assertEqual(listed.returncode, 0, listed.stderr)
            self.assertFalse(output.exists())
            exported = subprocess.run(command + ["--no-images"], capture_output=True, text=True)
            self.assertEqual(exported.returncode, 0, exported.stderr)
            for number, expected in ((1, ["LESSON 1 First", "Continuation"]), (2, ["LESSON 2 Second"])):
                with pymupdf.open(output / f"lesson_{number:02d}" / f"lesson_{number:02d}.pdf") as doc:
                    self.assertEqual([page.get_text().strip() for page in doc], expected)


class LegacySplitterTests(SplitterTests):
    script = Path(__file__).with_name("spliter.py")


if __name__ == "__main__":
    unittest.main()

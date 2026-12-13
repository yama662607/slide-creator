"""Test project-local PDF staging without launching PowerPoint."""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills/slide-creator/scripts/powerpoint_pdf_qa.py"
SPEC = importlib.util.spec_from_file_location("powerpoint_pdf_qa", SCRIPT)
qa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(qa)


class StagingTests(unittest.TestCase):
    def test_export_uses_project_copy_and_cleans_only_its_own_files(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder).resolve()
            deck = project / "原稿.pptx"
            deck.write_bytes(b"original")
            out = project / "qa" / "powerpoint-pdf"
            stage = qa.staging_folder(out, None)
            self.assertEqual(stage, out / "staging")
            stage.mkdir(parents=True)
            other = stage / "other.pdf"
            other.write_bytes(b"keep")

            def simulate_export(script, timeout):
                copy, = stage.glob("*.pptx")
                self.assertEqual(copy.read_bytes(), b"original")
                self.assertIn(qa.apple_string(str(copy)), script)
                self.assertIn(qa.apple_string(str(copy.with_suffix(".pdf"))), script)
                copy.with_suffix(".pdf").write_bytes(b"export")
                return subprocess.CompletedProcess([], 0, f"{copy.name}\n{copy}\n", "")

            with mock.patch.object(qa, "run_osascript", side_effect=simulate_export):
                pdf = out / "result.pdf"
                result = qa.export_pdf_with_powerpoint(deck, pdf, "deck", stage, 30, 1, False)
            self.assertTrue(result["ok"])
            self.assertEqual(deck.read_bytes(), b"original")
            self.assertEqual(pdf.read_bytes(), b"export")
            self.assertEqual(list(stage.iterdir()), [other])

    def test_explicit_project_folder(self):
        project = Path.cwd()
        self.assertEqual(qa.staging_folder(project / "qa", project / "work"),
                         (project / "work").resolve())

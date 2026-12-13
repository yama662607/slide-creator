"""Test shared PowerPoint staging and project-local results without launching PowerPoint."""
import importlib.util
import json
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
            stage = qa.staging_folder(out / "staging")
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
                result = qa.export_pdf_with_powerpoint(deck, pdf, stage, 30, 1, False)
            self.assertTrue(result["ok"])
            self.assertEqual(deck.read_bytes(), b"original")
            self.assertEqual(pdf.read_bytes(), b"export")
            self.assertEqual(list(stage.iterdir()), [other])

    def test_reuse_requires_unchanged_deck_and_export(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder).resolve()
            deck = project / "test.pptx"
            deck.write_bytes(b"deck 1")
            out = project / "qa" / "powerpoint-pdf"
            stage = qa.staging_folder(out / "staging")

            def simulate_export(script, timeout):
                copy, = stage.glob("*.pptx")
                copy.with_suffix(".pdf").write_bytes(b"pdf 1")
                return subprocess.CompletedProcess([], 0, f"{copy.name}\n{copy}\n", "")

            with mock.patch.object(qa, "run_osascript", side_effect=simulate_export):
                result = qa.process_deck(deck, "test", out, stage, 30, 1, 144, False, True, 3000)
            self.assertTrue(result["ok"])
            pdf = out / "test.pdf"
            self.assertEqual(qa.matching_pdf(deck, out), pdf)
            deck.write_bytes(b"deck 2")
            self.assertIsNone(qa.matching_pdf(deck, out))
            deck.write_bytes(b"deck 1")
            pdf.write_bytes(b"pdf 2")
            self.assertIsNone(qa.matching_pdf(deck, out))
            pdf.write_bytes(b"pdf 1")
            for data in ("{", "{}", json.dumps({**result, "ok": False})):
                (out / "manifest.json").write_text(data, encoding="utf-8")
                self.assertIsNone(qa.matching_pdf(deck, out))

    def test_explicit_project_folder(self):
        project = Path.cwd()
        self.assertEqual(qa.staging_folder(project / "work"),
                         (project / "work").resolve())

    def test_shared_folder_across_projects_and_failed_export_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(Path, "home", return_value=Path(tmp)):
            root = Path(tmp).resolve()
            stage = qa.staging_folder()
            self.assertEqual(stage, root / "Library/Application Support/slide-creator/PowerPoint")
            stage.mkdir(parents=True)
            unrelated = stage / "unrelated.pdf"
            unrelated.write_bytes(b"preserve")
            staged = []

            def simulate_export(script, timeout):
                copy, = stage.glob("*.pptx")
                staged.append(copy)
                copy.with_suffix(".pdf").write_bytes(copy.read_bytes())
                if len(staged) == 3:
                    return subprocess.CompletedProcess([], 1, "", "failed")
                return subprocess.CompletedProcess([], 0, f"{copy.name}\n{copy}\n", "")

            with mock.patch.object(qa, "run_osascript", side_effect=simulate_export):
                for name in ("A", "B", "failed"):
                    project = root / name
                    project.mkdir()
                    deck = project / "deck.pptx"
                    deck.write_bytes(name.encode())
                    out = project / "qa"
                    result = qa.process_deck(deck, "deck", out, qa.staging_folder(), 30, 1, 144, False, True, 3000)
                    self.assertEqual(result["ok"], name != "failed")
                    self.assertEqual(list(stage.iterdir()), [unrelated])
            self.assertEqual(len(set(staged)), 3)
            for name in ("A", "B"):
                self.assertEqual((root / name / "qa/deck.pdf").read_bytes(), name.encode())
            self.assertFalse((root / "failed/qa/deck.pdf").exists())

#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx>=1.0", "pillow>=10.0"]
# ///
"""Optional real Chrome check of storyboard rendering, with isolated outputs."""
import json
import tempfile
from pathlib import Path

from runtime_smoke import SCRIPTS, run


def exercise_browser(root):
    assets = SCRIPTS.parent / "assets/html-mock"
    plan = root / "preview.json"

    def render(source, expected=0):
        run("build_mock.py", source, "--out", root, "--overwrite")
        run("render_mock.py", root / "index.html", "--out", root, expected=expected)
        report = json.loads((root / "layout-report.json").read_text(encoding="utf-8"))
        assert not report["browser_errors"], report
        assert all((root / image).is_file() for image in report["page_images"])
        return report

    render(assets / "example.json")
    text = {"type": "text", "text": "Collision", "x": 1, "y": 1, "w": 4, "h": 1}
    pages = [
        {"id": "question", "title": "What changed?", "page_number": False},
        {"id": "full", "layout": "full", "title": "Overview",
         "blocks": [{"type": "figure", "src": str(assets / "example.svg")}]},
        {"id": "comparison", "layout": "free", "blocks": [text, text]},
    ]
    plan.write_text(json.dumps({"title": "Examples", "slides": pages}), encoding="utf-8")
    report = render(plan)
    assert not report["layout_issues"] and len(report["layout_warnings"]) == 1, report
    assert "comparison" in report["layout_warnings"][0]
    plan.write_text(json.dumps({"title": "Overflow", "slides": [
        {"id": "long", "title": "x" * 140},
    ]}), encoding="utf-8")
    assert render(plan, expected=1)["layout_issues"]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exercise_browser(Path(tmp))
    print("Browser checks passed")

#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx>=1.0", "pillow>=10.0"]
# ///
"""Exercise CLI outputs on real decks, malformed packages and storyboard plans."""
import json
import tempfile
import zipfile
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from runtime_smoke import SCRIPTS, run


def add_page(prs, lines, size=20):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    for y, line in enumerate(lines, 1):
        box = slide.shapes.add_textbox(Inches(1), Inches(y), Inches(7), Inches(0.7))
        para = box.text_frame.paragraphs[0]
        para.text = line
        para.font.size = Pt(size)
    return slide


def exercise_verifier(root):
    path = root / "test.pptx"
    receipt = root / "result.json"

    def check(*options, expected=0):
        run("verify_deck.py", path, *options, "--receipt", receipt, expected=expected)
        result = json.loads(receipt.read_text(encoding="utf-8"))
        assert result["passed"] == (expected == 0), result
        if expected:
            assert not all(result["checks"].values()), result
        return result

    prs = Presentation()
    prs.save(path)
    assert not check(expected=1)["checks"]["slide_count"]
    add_page(prs, ["３つの観測項目", "速度", "温度", "圧力"])
    add_page(prs, ["Todoist の利用状況", "A. Einstein", "①と②の差", "- 10 %"])
    prs.save(path)
    assert not check("--strict")["warnings"]
    original = path.read_bytes()
    run("verify_deck.py", path, "--receipt", path, expected=2)
    assert path.read_bytes() == original
    path.write_bytes(b"broken")
    assert check(expected=1)["problems"]  # old passing receipt replaced

    for temp in (20, 30, 40):
        add_page(prs, [f"温度 {temp} ℃", "同じ比較軸"])
    prs.save(path)
    result = check()
    assert not result["checks"]["layout_variety"] and len(result["warnings"]) == 1
    assert not check("--strict", expected=1)["problems"]

    slide = add_page(prs, ["対策は3つ", "冷却", "遮光"])
    slide.shapes[1].top = slide.shapes[2].top
    add_page(prs, ["[insert title]", "• sample"], size=12)
    prs.save(path)
    result = check()
    for key in ("count_consistency", "text_frame_bounds", "no_placeholder_debris",
                "native_lists", "text_readability_16pt"):
        assert not result["checks"][key], result
    assert len(result["warnings"]) >= 6 and not result["problems"]

    # Reuse the known-good package, modifying one feature at a time.
    base = root / "base.pptx"
    base.write_bytes(original)

    def rewrite(part, before, after):
        with zipfile.ZipFile(base) as source, zipfile.ZipFile(path, "w") as out:
            assert before in source.read(part)
            for name in source.namelist():
                data = source.read(name)
                out.writestr(name, data.replace(before, after, 1) if name == part else data)

    rewrite("ppt/_rels/presentation.xml.rels", b'"slides/slide1.xml"', b'"/ppt/slides/slide1.xml"')
    check("--strict")
    rewrite("[Content_Types].xml", b'</Types>',
            b'<Override PartName="/missing.xml" ContentType="application/xml"/></Types>')
    assert not check(expected=1)["checks"]["package_consistency"]
    rewrite("ppt/theme/theme1.xml", b"</a:theme>", b"")
    assert not check(expected=1)["checks"]["xml"]
    rewrite("ppt/slides/_rels/slide1.xml.rels", b"</Relationships>",
            b'<Relationship Id="rId999" Type="image" Target="../media/missing.png"/></Relationships>')
    assert not check(expected=1)["checks"]["relationships"]
    rewrite("ppt/slides/slide1.xml", b"</p:sld>",
            b'<p:timing><p:spTgt spid="999"/></p:timing></p:sld>')
    assert not check(expected=1)["checks"]["animation_targets"]
    rewrite("ppt/slides/slide1.xml", b"</p:spTree>",
            b'<p:grpSp><p:nvGrpSpPr><p:cNvPr id="42" name="group"/>'
            b'<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
            b'<p:sp><p:nvSpPr><p:cNvPr id="2" name="child"/><p:cNvSpPr/><p:nvPr/>'
            b'</p:nvSpPr><p:spPr/></p:sp></p:grpSp></p:spTree>')
    assert not check(expected=1)["checks"]["unique_shapes"]

    prs = Presentation()
    slide = add_page(prs, ["印刷用"], size=12)
    slide.shapes[0].name = "caption"
    prs.save(path)
    check("--profile", "poster", "--scale", 2, "--strict")
    output = run("poster_check.py", path, "--scale", 2, "--json")
    assert json.loads(output.stdout)["largest_font_pt"] == 24
    config = root / "font.json"
    entry = {"slide": 1, "shape": "caption", "role": "source", "reason": "credit"}
    config.write_text(json.dumps({"exceptions": [entry]}), encoding="utf-8")
    run("verify_deck.py", path, "--font-size-exceptions", config, "--receipt", config, expected=2)
    check("--font-size-exceptions", config, "--strict")
    entry["shape"] = "missing"
    config.write_text(json.dumps({"exceptions": [entry]}), encoding="utf-8")
    assert not check("--font-size-exceptions", config, expected=1)["checks"]["font_configuration"]
    table = slide.shapes.add_table(1, 1, Inches(1), Inches(3), Inches(6), Inches(1)).table
    para = table.cell(0, 0).text_frame.paragraphs[0]
    para.text = "TODO"
    para.font.size = Pt(8)
    prs.save(path)
    assert not check()["checks"]["no_placeholder_debris"]
    assert "TODO" in run("verify_deck.py", path, "--text").stdout
    findings = json.loads(run("poster_check.py", path, "--scale", 2, "--json", expected=1).stdout)
    assert any(f["level"] == "FAIL" and "cell 1,1" in f["message"] for f in findings["findings"])


def exercise_mock(root):
    source = root / "plan.json"
    asset = SCRIPTS.parent / "assets/html-mock/example.svg"
    plan = {"title": "Preview", "theme": {"body_pt": 14}, "slides": [
        {"id": "q", "title": "Why?", "page_number": False},
        {"id": "photo", "title": "Overview", "layout": "full",
         "blocks": [{"type": "figure", "src": str(asset)}]},
        {"id": "untitled", "blocks": [{"type": "text", "text": "Answer"}]},
    ]}

    def build(expected):
        source.write_text(json.dumps(plan), encoding="utf-8")
        run("build_mock.py", source, "--out", root, "--overwrite", expected=expected)

    build(0)
    html = (root / "index.html").read_text(encoding="utf-8")
    assert html.count('<header class="heading">') == 1
    assert html.count('<footer class="page-number">') == 1
    assert "data:image/svg+xml;base64," in html and "Overview" in (root / "plan.md").read_text(encoding="utf-8")
    plan["slides"][1]["blocks"] = []
    build(2)
    plan["slides"] = [{"id": "empty"}]
    build(2)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exercise_verifier(Path(tmp))
        exercise_mock(Path(tmp))
    print("Verification and storyboard tests passed")

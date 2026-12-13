#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx>=0.6.23", "lxml>=5.0"]
# ///
"""Check a PPTX without rendering or modifying it.

Package, reference, timing and media errors fail verification. Review warnings
for copy, typography and layout separately, or use --strict to fail on both.
--text extracts slide text only. For posters also run poster_check.py.
"""
import argparse
from collections import Counter
import json
import math
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

PAPER_MM = {"A0": (841, 1189), "A1": (594, 841), "A2": (420, 594),
            "A3": (297, 420), "A4": (210, 297)}
PLACEHOLDER_RE = re.compile(
    r"\b(?:lorem|ipsum|TODO|FIXME|X{3,}|placeholder)\b|\[insert\b|ここに(?:入力|テキスト)",
    re.IGNORECASE,
)
FAKE_LIST_MARKER_RE = re.compile(
    r"^\s*(?:"
    r"[•‣⁃◦▪▫●・]\s*"
    r"|[-–—*]\s+(?![0-9０-９])"
    r"|(?:[0-9０-９]{1,2}[.)．）]|[A-Za-zＡ-Ｚａ-ｚ][)）])\s+"
    r"|[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳](?![とやのを])\s*"
    r")"
)
BULLET_TAGS = ("buChar", "buAutoNum", "buBlip")
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
COUNT_IN_TITLE_RE = re.compile(
    r"(?<![0-9０-９.])([0-9０-９]+)\s*(?:つ|個|段階|ステップ|フェーズ|点|項目|柱|"
    r"stages?\b|steps?\b|phases?\b|pillars?\b|points?\b)",
    re.IGNORECASE
)


def detect_paper(w_mm: float, h_mm: float, tol: float = 3.0) -> str | None:
    """Return 'A0 portrait' etc. when the size matches an ISO A size."""
    for name, (a, b) in PAPER_MM.items():
        if abs(w_mm - a) <= tol and abs(h_mm - b) <= tol:
            return f"{name} portrait"
        if abs(w_mm - b) <= tol and abs(h_mm - a) <= tol:
            return f"{name} landscape"
    return None


class Report:
    def __init__(self):
        self.problems = []
        self.warnings = []
        self.checks = {}
        self.slide_count = None

    def check(self, key, messages, *, advisory=False):
        self.checks[key] = not messages
        target = self.warnings if advisory else self.problems
        target.extend(messages)
        if not messages:
            print(f"  ok   {key}")
        for message in messages:
            print("  WARN" if advisory else "  FAIL", message)


def _has_native_list_marker(el, ns: dict[str, str]) -> bool:
    return any(el.find(f"a:{tag}", namespaces=ns) is not None
               for tag in BULLET_TAGS)


def _paragraph_has_native_list_marker(para, text_body, ns: dict[str, str]) -> bool:
    ppr = para.find("a:pPr", namespaces=ns)
    level = 0
    if ppr is not None:
        if _has_native_list_marker(ppr, ns):
            return True
        if ppr.find("a:buNone", namespaces=ns) is not None:
            return False
        raw_level = ppr.get("lvl")
        if raw_level and raw_level.isdigit():
            level = int(raw_level)

    # PowerPoint can inherit bullets from the text body's list style.
    lst_style = text_body.find("a:lstStyle", namespaces=ns)
    if lst_style is None:
        return False
    lvl_ppr = lst_style.find(f"a:lvl{level + 1}pPr", namespaces=ns)
    if lvl_ppr is None:
        return False
    if lvl_ppr.find("a:buNone", namespaces=ns) is not None:
        return False
    return _has_native_list_marker(lvl_ppr, ns)


def _rels_name_for_part(part_name: str) -> str:
    part = Path(part_name)
    return (part.parent / "_rels" / f"{part.name}.rels").as_posix()


def _content_type_extension(part_name: str) -> str:
    if part_name.endswith(".rels"):
        return "rels"
    return Path(part_name).suffix.lower().lstrip(".")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pptx")
    p.add_argument("--strict", action="store_true", help="fail on advisory findings too")
    p.add_argument("--text", action="store_true",
                   help="dump per-slide text and exit")
    p.add_argument("--font-size-exceptions", type=Path,
                   help="JSON allowlist of exact slide/shape names, roles and reasons for small auxiliary text")
    p.add_argument("--receipt", type=Path,
                   help="path to write deterministic JSON receipt")
    p.add_argument("--profile", choices=["slide", "poster"], default="slide",
                   help="poster: report page size in mm and require one slide")
    p.add_argument("--scale", type=float, default=1.0, metavar="N",
                   help="poster only: page is built at 1/N of the print size "
                        "(print size = page x N)")
    args = p.parse_args()
    if not math.isfinite(args.scale) or args.scale <= 0:
        p.error("--scale must be finite and greater than zero")
    if args.text and args.receipt:
        p.error("--text extracts text only and cannot produce a verification receipt")
    path = Path(args.pptx)
    if args.receipt:
        for source in (path, args.font_size_exceptions):
            if source and (args.receipt.resolve() == source.resolve() or
                           (args.receipt.exists() and source.exists() and args.receipt.samefile(source))):
                p.error("receipt must be separate from the input files")
    report = Report()
    try:
        with zipfile.ZipFile(path) as zf:
            verify(zf, args, report)
    except Exception as error:
        # The reader can raise different exceptions for malformed parts.
        # A failed inspection must also replace any previous success receipt.
        report.check("verification_complete", [f"{path}: {type(error).__name__}: {error}"])
    if args.text:
        if report.problems:
            sys.exit(1)
        return

    passed = not report.problems and not (args.strict and report.warnings)
    if args.receipt:
        data = {
            "passed": passed, "deck": str(path), "slide_count": report.slide_count,
            "strict": args.strict, "problems": report.problems,
            "warnings": report.warnings, "checks": report.checks,
        }
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
        print(f"Receipt written to {args.receipt}")
    print(f"RESULT: {'PASS' if passed else 'FAIL'} "
          f"(errors: {len(report.problems)}, warnings: {len(report.warnings)})")
    if not passed:
        sys.exit(1)


def verify(zf, args, report):
    path = Path(args.pptx)
    if bad := zf.testzip():
        raise ValueError(f"corrupt ZIP member: {bad}")
    entries = zf.namelist()
    names = set(entries)
    file_names = {n for n in names if not n.endswith("/")}
    if "[Content_Types].xml" not in names:
        raise ValueError("[Content_Types].xml missing at archive root "
                 "(usually a re-zip that included the parent directory)")

    from lxml import etree
    entry_counts = Counter(entries)
    duplicate_entries = sorted(
        name for name, count in entry_counts.items()
        if count > 1 and not name.endswith("/")
    )
    try:
        ct_root = etree.fromstring(zf.read("[Content_Types].xml"))
    except etree.XMLSyntaxError as e:
        raise ValueError(f"[Content_Types].xml is not well-formed XML: {e}")
    CT_NS = {"ct": "http://schemas.openxmlformats.org/package/2006/content-types"}
    overrides_by_part: dict[str, list[str | None]] = {}
    for override in ct_root.findall("ct:Override", namespaces=CT_NS):
        part_name = override.get("PartName", "").lstrip("/")
        if part_name:
            overrides_by_part.setdefault(part_name, []).append(
                override.get("ContentType")
            )
    missing_overrides = [
        part_name for part_name in overrides_by_part
        if part_name not in file_names
    ]
    duplicate_overrides = sorted(
        part_name for part_name, content_types in overrides_by_part.items()
        if len(content_types) > 1
    )
    defaults_by_ext: dict[str, list[str | None]] = {}
    for default in ct_root.findall("ct:Default", namespaces=CT_NS):
        ext = (default.get("Extension") or "").lower()
        if ext:
            defaults_by_ext.setdefault(ext, []).append(default.get("ContentType"))
    duplicate_defaults = sorted(
        ext for ext, content_types in defaults_by_ext.items()
        if len(content_types) > 1
    )
    parts_without_content_type = []
    for part_name in sorted(file_names):
        if part_name == "[Content_Types].xml":
            continue
        ext = _content_type_extension(part_name)
        if part_name not in overrides_by_part and ext not in defaults_by_ext:
            parts_without_content_type.append(part_name)

    # --- python-pptx re-open ---------------------------------------------
    try:
        from pptx import Presentation
        prs = Presentation(str(path))
        n_slides = len(prs.slides)
    except Exception as e:
        raise ValueError(f"python-pptx cannot open the file: {e}") from e

    report.slide_count = n_slides
    if args.text:
        for i, slide in enumerate(prs.slides, 1):
            print(f"## Slide {i}")
            for para in slide._element.xpath(".//a:p"):
                text = "".join(node.text or "" for node in para.xpath(".//a:t")).strip()
                if text:
                    print(text)
            print()
        return

    print(f"verifying {path} ({n_slides} slides)")
    report.check("zip_integrity", [f"duplicate ZIP entries: {duplicate_entries}"] if duplicate_entries else [])
    page_errors = []
    if args.profile == "poster":
        w_mm = prs.slide_width / 36000 * args.scale
        h_mm = prs.slide_height / 36000 * args.scale
        paper = detect_paper(w_mm, h_mm)
        print(f"  info print size {w_mm:.0f} x {h_mm:.0f} mm = {paper or 'non-ISO size'}")
        if n_slides != 1:
            page_errors.append(f"a poster should be a single slide, found {n_slides}")
    elif not n_slides:
        page_errors.append("presentation contains no slides")
    report.check("slide_count", page_errors)
    report.check("package_consistency", [
        f"{label}: {items}" for label, items in (
            ("missing parts in content type overrides", missing_overrides),
            ("duplicate content type overrides", duplicate_overrides),
            ("duplicate content type defaults", duplicate_defaults),
            ("package parts without content type", parts_without_content_type),
        ) if items
    ])

    # --- relationship targets exist --------------------------------------
    NS = {
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
        "r": R_NS,
    }
    missing = []
    duplicate_rel_ids = []
    bad_external_targets = []
    rel_ids_by_rels: dict[str, set[str]] = {}
    for rels_name in sorted(n for n in names if n.endswith(".rels")):
        base = Path(rels_name).parent.parent  # e.g. ppt/slides
        root = etree.fromstring(zf.read(rels_name))
        ids = [rel.get("Id") for rel in root if rel.get("Id")]
        rel_ids_by_rels[rels_name] = set(ids)
        dups = sorted(rid for rid, count in Counter(ids).items() if count > 1)
        if dups:
            duplicate_rel_ids.append(f"{rels_name}: {dups}")
        for rel in root:
            target, mode = rel.get("Target", ""), rel.get("TargetMode", "Internal")
            if not target.strip():
                if mode == "External":
                    bad_external_targets.append(
                        f"{rels_name}: {rel.get('Id', '<no id>')} has empty external Target"
                    )
                else:
                    missing.append(
                        f"{rels_name}: {rel.get('Id', '<no id>')} has empty Target"
                    )
                continue
            if mode == "External":
                continue
            resolved = posixpath.normpath(posixpath.join(base.as_posix(), target)).lstrip("/")
            if resolved not in file_names:
                missing.append(f"{rels_name}: {target}")

    bad_rel_refs = []
    xml_parts = [
        n for n in names
        if n.endswith(".xml")
        and not n.endswith(".rels")
        and n != "[Content_Types].xml"
    ]
    malformed = []
    for part_name in sorted(xml_parts):
        rels_name = _rels_name_for_part(part_name)
        rel_ids = rel_ids_by_rels.get(rels_name)
        try:
            root = etree.fromstring(zf.read(part_name))
        except etree.XMLSyntaxError as error:
            malformed.append(f"{part_name}: {error}")
            continue
        for el in root.iter():
            for attr_name, value in el.attrib.items():
                attr = etree.QName(attr_name)
                if attr.namespace != R_NS:
                    continue
                where = (
                    f"{part_name}: {attr.localname} on "
                    f"<{etree.QName(el).localname}>"
                )
                if not value:
                    bad_rel_refs.append(f"{where} is empty")
                elif rel_ids is None:
                    bad_rel_refs.append(f"{where}={value!r} but {rels_name} is missing")
                elif value not in rel_ids:
                    bad_rel_refs.append(f"{where}={value!r} is not defined in {rels_name}")
    report.check("xml", malformed)
    report.check("relationships", [
        f"{label}: {items}" for label, items in (
            ("unresolved relationship targets", missing),
            ("duplicate relationship ids", duplicate_rel_ids),
            ("empty external relationship targets", bad_external_targets),
            ("unresolved relationship references in XML", bad_rel_refs),
        ) if items
    ])

    dup_report, bad_animation_targets = [], []
    debris, fake_list_markers = [], []
    for i, slide in enumerate(prs.slides, 1):
        root = slide._element
        # Count group children too. A compatibility fallback can mirror the
        # primary shape with the same ID, so use the primary branch only.
        ids = Counter(root.xpath(
            ".//p:cNvPr[not(ancestor::*[local-name()='Fallback'])]/@id"
        ))
        dups = sorted(key for key, count in ids.items() if count > 1)
        if dups:
            dup_report.append(f"slide {i}: duplicate shape ids {dups}")
        for tgt in root.findall(".//p:timing//p:spTgt", namespaces=NS):
            spid = tgt.get("spid")
            if spid not in ids:
                bad_animation_targets.append(f"slide {i}: spid {spid} not in shape ids")
        for body in root.xpath(".//*[local-name()='txBody']"):
            for para in body.findall("a:p", namespaces=NS):
                text = "".join(node.text or "" for node in para.findall(".//a:t", NS)).strip()
                if PLACEHOLDER_RE.search(text):
                    debris.append(f"slide {i}: possible placeholder {text[:60]!r}")
                if FAKE_LIST_MARKER_RE.match(text) and not _paragraph_has_native_list_marker(para, body, NS):
                    fake_list_markers.append(f"slide {i}: possible typed list marker {text[:60]!r}")
    report.check("unique_shapes", dup_report)
    report.check("animation_targets", bad_animation_targets)
    report.check("no_placeholder_debris", debris, advisory=True)
    report.check("native_lists", fake_list_markers, advisory=True)

    # --- text readability (static; no package changes or rendering) ---------
    from text_readability import check_text_sizes, load_exceptions
    exceptions, config_errors = [], []
    if args.font_size_exceptions:
        try:
            exceptions = load_exceptions(args.font_size_exceptions)
        except (OSError, ValueError, TypeError) as error:
            config_errors.append(f"font-size exceptions: {error}")
    scale = args.scale if args.profile == "poster" else 1
    font_issues, exempted, errors = check_text_sizes(prs, exceptions, scale)
    report.check("font_configuration", config_errors + errors)
    report.check("text_readability_16pt", font_issues, advisory=True)
    for message in exempted:
        print(f"  EXEMPT {message}")

    review_layout(prs, report)

    # --- media health -------------------------------------------------------
    errors = []
    media = [n for n in sorted(names) if n.startswith("ppt/media/")
             and n.lower().endswith((".mp4", ".m4v", ".mov", ".avi", ".wmv"))]
    if media:
        if shutil.which("ffprobe") is None:
            errors.append("videos present but ffprobe unavailable — cannot verify")
        else:
            with tempfile.TemporaryDirectory() as folder:
                for m in media:
                    tmp = Path(folder) / Path(m).name
                    tmp.write_bytes(zf.read(m))
                    proc = subprocess.run(
                        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(tmp)],
                        capture_output=True, text=True)
                    if proc.returncode:
                        errors.append(f"{m}: ffprobe error: {proc.stderr.strip()[:120]}")
                        continue
                    streams = json.loads(proc.stdout).get("streams", [])
                    video = next((s for s in streams if s.get("codec_type") == "video"), {})
                    codec, pix = video.get("codec_name"), video.get("pix_fmt")
                    if codec != "h264" or pix != "yuv420p":
                        errors.append(f"{m}: codec={codec}/{pix} (expected h264/yuv420p)")
    report.check("media", errors)


def review_layout(prs, report):
    counts, repeated, overlaps = [], [], []
    previous = None
    start = 1
    for i, slide in enumerate(prs.slides, 1):
        native_title = slide.shapes.title
        title = native_title
        if title is None or not title.has_text_frame or not title.text.strip():
            title = next((s for s in slide.shapes if s.has_text_frame and s.text.strip()), None)
        match = COUNT_IN_TITLE_RE.search(title.text) if title is not None else None
        item_count = 0
        frames = {}
        signature = []
        for shape in slide.shapes:
            rect = (shape.left, shape.top, shape.width, shape.height)
            if None in rect or not shape.width or not shape.height:
                continue
            has_text = shape.has_text_frame and shape.text.strip()
            if has_text:
                if rect in frames:
                    overlaps.append(f"slide {i}: identical text bounds for {frames[rect]!r} and {shape.name!r}")
                frames[rect] = shape.name
            if shape == native_title or (prs.slide_height and shape.top > prs.slide_height * 0.9
                                         and shape.height < prs.slide_height * 0.1):
                continue
            if match and has_text and shape != title:
                item_count += sum(bool(p.text.strip()) for p in shape.text_frame.paragraphs)
            signature.append((shape._element.tag, *rect))
        if match and item_count and item_count != int(match[1]):
            counts.append(f"slide {i}: {title.text!r} suggests {match[1]} items, found {item_count} text paragraphs")
        signature.sort()
        if previous != signature:
            start = i
        elif signature and i - start == 2:
            repeated.append(f"slides {start}–{i}: repeated layout, check comparison or progression")
        previous = signature
    report.check("count_consistency", counts, advisory=True)
    report.check("layout_variety", repeated, advisory=True)
    report.check("text_frame_bounds", overlaps, advisory=True)


if __name__ == "__main__":
    main()

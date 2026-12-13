#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pypdfium2>=4.30", "pillow>=10.0"]
# ///
"""Inspect a PDF or preview a static PPTX without launching PowerPoint.

A PDF goes directly to PDFium. For PPTX, reuse an exact matching export or
use an isolated LibreOffice conversion under --out. This is an approximation: check the output for font
substitution, changed spacing and altered equations. No input is re-saved.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree
from pathlib import Path

SOFFICE_APP = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")


def find_soffice() -> str:
    if SOFFICE_APP.is_file():
        return str(SOFFICE_APP)
    on_path = shutil.which("soffice")
    if on_path:
        return on_path
    sys.exit(
        "error: LibreOffice (soffice) not found. Install LibreOffice or put "
        "'soffice' on PATH (tried /Applications/LibreOffice.app and PATH)."
    )


def parse_slides(spec: str) -> list[int]:
    try:
        slides = sorted({int(s) for s in spec.split(",") if s.strip()})
    except ValueError:
        sys.exit(f"error: --slides must be comma-separated integers, got {spec!r}")
    if not slides or any(n < 1 for n in slides):
        sys.exit("error: slide numbers are 1-indexed positive integers")
    return slides


def conversion_environment():
    """Let headless macOS builds see installed fonts without changing system settings."""
    env = os.environ.copy()
    if sys.platform == "darwin" and "FONTCONFIG_FILE" not in env:
        for prefix in ("/opt/homebrew", "/usr/local", ""):
            config = Path(f"{prefix}/etc/fonts/fonts.conf")
            if config.is_file():
                env["FONTCONFIG_FILE"] = str(config)
                break
    return env


def has_shape_animations(deck: Path) -> bool:
    # Video playback has timing nodes too. Match shape effects specifically.
    ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    effects = {ns + tag for tag in ("anim", "animClr", "animEffect", "animMotion",
                                   "animRot", "animScale", "set")}
    with zipfile.ZipFile(deck) as archive:
        for name in archive.namelist():
            if name.startswith("ppt/slides/") and name.endswith(".xml"):
                if any(node.tag in effects for node in ElementTree.fromstring(archive.read(name)).iter()):
                    return True
    return False


def approximate_pdf(deck: Path, workspace: Path) -> Path:
    # A separate profile prevents routing the command through a live GUI instance.
    profile = (workspace / "profile").as_uri()
    proc = subprocess.run(
        [find_soffice(), f"-env:UserInstallation={profile}", "--headless",
         "--convert-to", "pdf", "--outdir", str(workspace), str(deck.resolve())],
        capture_output=True, text=True, timeout=300, env=conversion_environment(),
    )
    pdf = workspace / (deck.stem + ".pdf")
    if proc.returncode != 0 or not pdf.is_file():
        detail = (proc.stderr or proc.stdout or "").strip()[:300]
        sys.exit(f"error: LibreOffice PDF conversion produced no PDF. {detail}")
    return pdf


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck", type=Path, help="static .pptx or existing .pdf (never modified)")
    ap.add_argument("--powerpoint-dir", type=Path, default=Path("qa/powerpoint-pdf"),
                    help="look for an unchanged PowerPoint export in this directory")
    ap.add_argument("--slides",
                    help="comma-separated 1-indexed slide numbers, default all")
    ap.add_argument("--out", required=True, type=Path,
                    help="output directory for slide<N>.png files")
    ap.add_argument("--scale", type=float, default=1.7,
                    help="PDFium render scale (default 1.7 ≈ 1224px wide for 16:9)")
    ap.add_argument("--max-side", type=int, default=3000,
                    help="cap on the PNG's long side in px (default 3000; "
                         "keeps A0 posters from rendering at 5000+ px)")
    args = ap.parse_args()

    if not args.deck.is_file():
        sys.exit(f"error: deck not found: {args.deck}")
    if args.deck.suffix.lower() not in (".pdf", ".pptx"):
        ap.error("expected a PDF or PPTX")
    from_pdf = args.deck.suffix.lower() == ".pdf"
    slides = parse_slides(args.slides) if args.slides else None
    args.out.mkdir(parents=True, exist_ok=True)

    import pypdfium2 as pdfium
    from powerpoint_pdf_qa import make_contact_sheet, matching_pdf

    existing = args.deck if from_pdf else matching_pdf(args.deck, args.powerpoint_dir)
    if existing is None and has_shape_animations(args.deck):
        sys.exit("Shape animations detected. Supply a matching PDF or review the static deck before animation.")

    with tempfile.TemporaryDirectory(prefix="render_slides_", dir=args.out.resolve()) as tmp:
        pdf_path = existing or approximate_pdf(args.deck, Path(tmp))
        pdf = pdfium.PdfDocument(pdf_path)
        try:
            n_pages = len(pdf)
            written, skipped = [], []
            for n in slides or range(1, n_pages + 1):
                if n > n_pages:
                    skipped.append(n)
                    continue
                scale = min(args.scale, args.max_side / max(pdf[n - 1].get_size()))
                bitmap = pdf[n - 1].render(scale=scale)
                out_png = args.out / f"slide{n}.png"
                bitmap.to_pil().save(out_png)
                written.append(out_png)
        finally:
            pdf.close()

    for p in written:
        print(f"wrote {p}")
    if skipped:
        print(f"warning: skipped slide(s) {skipped} — PDF has only {n_pages} page(s)",
              file=sys.stderr)
    if not written:
        sys.exit(1)
    if slides is None:
        make_contact_sheet(written, args.out / "contact-sheet.png")
    if from_pdf:
        print("Rendered the supplied PDF. Confirm that it matches the intended deck revision.")
    elif existing:
        print(f"Reused PowerPoint PDF with matching deck and PDF hashes: {existing}")
    else:
        print("APPROXIMATE LibreOffice preview. Check fonts, spacing and equations. "
              "Videos show poster frames only.")


if __name__ == "__main__":
    main()

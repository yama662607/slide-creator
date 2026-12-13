# Inspect the deliverable

Run from the presentation project. Set `SKILL_DIR` to the installed skill directory.

## PPTX verification

```bash
uv run "$SKILL_DIR/scripts/verify_deck.py" deck.pptx --receipt qa/verification.json
```

- Resolve package, XML, relationship, shape ID, timing target and video errors. Invalid exception files and unmatched exception targets also fail. Preserve the original when diagnosing a supplied file.
- Review warnings in context. A repeated composition may be ideal for comparisons. Inspect apparent placeholders, list markers, heading counts, small or unresolved type, and coincident text frames. Correct real problems without changing deliberate choices just to clear a warning.
- By default exit 0 means the required checks passed, possibly with warnings. Use `--strict` to make warnings fail too. The receipt records `passed` for the selected policy, `problems` for errors, `warnings` separately, and individual `checks`. A false advisory check can coexist with a passing result. `--text` is extraction only.
- For [subset edits](editing.md), compare with the original. Distinguish pre-existing issues from regressions and keep unrelated objects intact.

## Visual inspection

Start with a local preview. These commands do not launch PowerPoint or request access through it.

```bash
uv run "$SKILL_DIR/scripts/render_slides.py" deck.pptx --out qa/preview
# Or inspect an existing PDF directly
uv run "$SKILL_DIR/scripts/render_slides.py" deck.pdf --out qa/pdf-preview
```

The default produces all pages and a contact sheet. Use `--slides 1,2` for selected pages. For PPTX input the helper looks in `qa/powerpoint-pdf` (or `--powerpoint-dir`) for a successful export whose deck and PDF hashes still match. Otherwise it makes a read-only, approximate LibreOffice preview of a static deck in the project. Inspect Japanese glyphs and equations for substitution. Never re-save the PPTX with LibreOffice. For animated decks use a matching PDF or the pre-animation static version. A directly supplied PDF requires an independent revision check.

**Native export on macOS** can prompt for file access. Skip this path when the user wants no prompts. When a native export is necessary and other presentations are closed, use:

```bash
uv run "$SKILL_DIR/scripts/powerpoint_pdf_qa.py" deck.pptx --out qa/powerpoint-pdf --pdf-only
```

The helper stages a uniquely named copy and PDF in `<out>/staging` and removes them after success unless `--keep-staging` is set. Keep both folders inside the presentation project. If access is requested, check for a valid output before retrying. Leave unrelated presentations alone. Do not grant permissions automatically. An existing accessible project folder can be specified with `--staging-dir`.

Check animations in PowerPoint when possible and verify video duration and last frames separately. For HTML, open the page in a browser.

Look at the sequence, then inspect new and changed pages at presentation size. Check clipping, unexpected overlap, missing glyphs or figures, contrast, wrap points, and whether labels and essential conditions remain readable. Check the evidence against the wording and verify numbers in context. In Japanese, preserve technical terms and natural phrase boundaries. Remove vague claims and repetitive filler.

Inspect what remains visible across reveals and in the requested export. After corrections, repeat the affected checks. State any limitations if the target renderer or playback was unavailable.

## Posters

Verify the physical page size, margins, type at viewing distance, effective image resolution, credits and any QR destination. Inspect the print PDF at full size and the takeaway at thumbnail size. See [poster.md](poster.md).

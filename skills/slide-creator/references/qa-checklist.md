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

### Native PowerPoint on macOS

Prefer the matching PowerPoint export for final visual review. If the deck changed, run the following with unrelated presentations closed. Leave other presentations alone. Use the local preview instead if no prompts are acceptable.

```bash
uv run "$SKILL_DIR/scripts/powerpoint_pdf_qa.py" deck.pptx --out qa/powerpoint-pdf
```

The helper prints the actual shared staging path. The default is `~/Library/Application Support/slide-creator/PowerPoint`. If prompted, the user can grant access to this dedicated folder. Keep it in place so PowerPoint can reuse the grant across projects. Never grant access automatically or request a broader folder.

Only the uniquely named working copy and intermediate PDF use this folder. The helper removes its own copies after normal completion or a handled failure unless `--keep-staging` is set. Results stay under the project's `--out`. Use `--pdf-only` to skip rasterization. For project isolation, override the working folder with `--staging-dir qa/powerpoint-pdf/staging`. A different folder may need a separate grant.

### Local preview without opening PowerPoint

```bash
uv run "$SKILL_DIR/scripts/render_slides.py" deck.pptx --out qa/preview
uv run "$SKILL_DIR/scripts/render_slides.py" deck.pdf --out qa/pdf-preview
```

The default produces all pages and a contact sheet. Use `--slides 1,2` for selected pages. For PPTX input the helper looks in `qa/powerpoint-pdf` (or `--powerpoint-dir`) for a successful export whose deck and PDF hashes still match. Otherwise it makes a read-only, approximate LibreOffice preview of a static deck in the project. Inspect Japanese glyphs and equations for substitution. Never re-save the PPTX with LibreOffice. For animated decks use a matching PDF or the pre-animation static version. A directly supplied PDF requires an independent revision check.

Check animations in PowerPoint when possible and verify video duration and last frames separately. For HTML, open the page in a browser.

Look at the sequence, then inspect new and changed pages at presentation size. Check clipping, unexpected overlap, missing glyphs or figures, contrast, wrap points, and whether labels and essential conditions remain readable. Check the evidence against the wording and verify numbers in context. In Japanese, preserve technical terms and natural phrase boundaries. Remove vague claims and repetitive filler.

Inspect what remains visible across reveals and in the requested export. After corrections, repeat the affected checks. State any limitations if the target renderer or playback was unavailable.

## Posters

Verify the physical page size, margins, type at viewing distance, effective image resolution, credits and any QR destination. Inspect the print PDF at full size and the takeaway at thumbnail size. See [poster.md](poster.md).

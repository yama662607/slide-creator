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

For PowerPoint on macOS, with no other presentations open, export the static deck.

```bash
uv run "$SKILL_DIR/scripts/powerpoint_pdf_qa.py" deck.pptx --out qa/powerpoint-pdf --pdf-only
```

The helper stages a uniquely named copy and PDF in `<out>/staging` and removes them after success unless `--keep-staging` is set. Keep the output and staging folders inside the presentation project to reduce macOS access prompts. If PowerPoint requests access, check the paths and use `--staging-dir` with an existing accessible project folder. A project folder may still prompt. Check for an existing valid PDF before retrying. Leave unrelated open presentations alone. Inspect the exported PDF.

If PowerPoint export is unavailable, `uv run "$SKILL_DIR/scripts/render_slides.py" deck.pptx --slides 1,2 --out qa/approx` provides an approximate LibreOffice preview for the specified static slides. Japanese glyphs may disappear even when present in the file. Compare with `verify_deck.py --text` before changing source content. Avoid re-saving or passing animated decks through LibreOffice. Check animations in PowerPoint and verify video duration and last frames separately. For HTML, open the actual page in a browser.

Look at the sequence, then inspect new and changed pages at presentation size. Check clipping, unexpected overlap, missing glyphs or figures, contrast, wrap points, and whether labels and essential conditions remain readable. Check the evidence against the wording and verify numbers in context. In Japanese, preserve technical terms and natural phrase boundaries. Remove vague claims and repetitive filler.

Inspect what remains visible across reveals and in the requested export. After corrections, repeat the affected checks. State any limitations if the target renderer or playback was unavailable.

## Posters

Verify the physical page size, margins, type at viewing distance, effective image resolution, credits and any QR destination. Inspect the print PDF at full size and the takeaway at thumbnail size. See [poster.md](poster.md).

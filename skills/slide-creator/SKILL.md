---
name: slide-creator
description: "Create, inspect, edit and verify PowerPoint (.pptx) presentations, research talks, academic posters and HTML slide previews. Includes editable equations, video, animations and preserving hand edits. スライド作成、進捗報告、論文紹介、学会ポスター。"
license: MIT
metadata:
  compatibility: "Bundled Python helpers use uv. Bun for JS builds or LaTeX conversion, ffmpeg/ffprobe for video. PowerPoint for Mac PDF export or approximate LibreOffice preview."
---

# Slide Creator

Start with the audience, the evidence and the requested deliverable. Infer routine choices from the material, any relevant local `deck-profile.md` and the user's preferences. Ask only when an unresolved fact or decision would materially change the result.

## Choose the shortest useful path

- **New deck or redesign** — build directly in the requested format. Choose the narrative, layout and tools. Custom code, native PowerPoint shapes, SVG, plots and handwritten HTML/CSS are all valid. For a JS build see [PptxGenJS](references/creating.md). Keep useful sources for regeneration.
- **Collaborative planning** — when the user wants to decide together, show the smallest useful comparison (outline, a representative slide, or [optional storyboard](references/html-mock.md)). Explain what each choice changes. A preview-only request ends at the preview.
- **Read or inspect** — `uv run scripts/verify_deck.py deck.pptx --text` or `uv run scripts/ingest_deck.py deck.pptx`. No design workflow needed.
- **Edit** — respect the scope of the [requested change](references/editing.md), [template](references/template-following.md) or [hand-made master](references/improving-existing-decks.md). Work on a copy. Before rebuilding over a live deck, [reconcile hand edits](references/roundtrip.md) using [capture and diff](references/capturing-manual-edits.md) and `scripts/safe_rebuild.py`.
- **Print poster** — check dimensions, effective resolution and type at print size with [poster tools](references/poster.md).

## Design for the material

Make the point or question clear. Use repeated layouts for comparison, a full-frame image for detail, or a few words for a pause when they serve the talk. Choose spacing, type and color for the actual viewing conditions. Preserve editability where useful.

For technical claims, check values, units, conditions and sources. Separate measurements, assumptions and interpretations. Keep essential context visible. Use notes for supporting detail, questions and delivery cues.

Optional references by need: [scientific evidence](references/content-planning.md), [genre examples](references/design-profiles.md), [figures](references/visual-exhibits.md), [Japanese fonts](references/text-readability.md).

## PowerPoint-specific safeguards

Run commands from the user's presentation project. Resolve `scripts/...` against this skill's directory. Keep the working copy, PDF conversion and previews **inside the project** (e.g. `--out qa/powerpoint-pdf`). PowerPoint may ask for file access outside it. If prompted, check the output before retrying and reuse an accessible project folder. Do not fall back to system temp or Office container paths.

- For generated packages with stale content types, use `scripts/normalize_package.py` before post-processing. Check structure before layering complex changes.
- After the base file exists, add [native equations](references/equations.md) and [embedded video](references/video.md) as needed. Check actual video content with `scripts/check_video.py`.
- Inspect the static rendering before adding [animations](references/animations.md) last. Preserve existing timing targets during edits. Never re-save via LibreOffice or render animated decks through it. Verify the finished package and check playback in PowerPoint when available.

## Before delivery

Inspect the actual output, fix problems and recheck. For PPTX run `uv run scripts/verify_deck.py deck.pptx`. Resolve errors and judge warnings against the intended use. For routine visual QA use `uv run scripts/render_slides.py deck.pptx --out qa/preview`. It never launches PowerPoint. It reuses a matching PDF or produces an approximate static preview. You can also pass an existing PDF directly. Use native PowerPoint export only when needed for the requested result and compatible with the user's preference about prompts. If prompts must be avoided, stay on the local preview path and report any fidelity gaps. See [QA and receipt semantics](references/qa-checklist.md). Report material assumptions and any unverified parts accurately.

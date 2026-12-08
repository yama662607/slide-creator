---
name: slide-creator
description: "Create, inspect, and edit PowerPoint (.pptx) decks. For new decks and broad restructuring, review narrative and content selection with Markdown/HTML storyboards before PPTX. Supports native LaTeX-to-OMML equations, embedded videos, animations, and safe PowerPoint hand-edit workflows. Use for slide decks, presentations, academic talks, A0 academic posters (ポスター), 進捗報告, 論文紹介, スライド, and HTML slide mocks."
license: MIT
compatibility: "Needs uv and bun (run bun install once in scripts/omml). Microsoft PowerPoint for Mac gives the high-fidelity PDF check; LibreOffice is a read-only fallback. Video features need ffmpeg and ffprobe."
---

# slide-creator

Scientific/academic PPTX toolkit with native LaTeX→OMML equations, auto-play video, animations, HTML storyboards, and safe PowerPoint hand-edit round-tripping.

## 1. Classify the Task & Load Only Matching References

Pick the smallest mode that solves the request, then read only the linked references:

- **Read / analyze**: `uv run scripts/verify_deck.py deck.pptx --text` or unzip XML. Do not load design rules unless critique is requested.
- **Targeted edit**: preserve existing design; edit only requested slides/objects (`references/editing.md`), then verify. Skip intake/brief gates.
- **Template-following**: clone-and-edit the supplied deck (`references/template-following.md`). The template is the design system.
- **Improve an existing hand-made deck**: ingest first (`scripts/ingest_deck.py`), then make surgical edits (`references/improving-existing-decks.md`).
- **Poster (A0/A1; "ポスター")**: read [references/poster.md](references/poster.md) (`poster` profile; §0 for new posters, §10 for hand-edited masters).
- **New deck / broad restructuring**:
  1. **Pre-build dialogue & Proof gate**: read [references/pre-build-dialogue.md](references/pre-build-dialogue.md) (single-batch intake, "おまかせ"/non-interactive bypass, `deck-profile.md`, Ghost Deck + intensity rhythm, 1-slide Proof check).
  2. **Content & visual plan**: read [references/content-planning.md](references/content-planning.md), [references/design-principles.md](references/design-principles.md), and [references/design-profiles.md](references/design-profiles.md).
  3. **HTML storyboard**: generate static Markdown/HTML from the content plan (`scripts/build_mock.py` + `scripts/render_mock.py`; [references/html-mock.md](references/html-mock.md)) and inspect Horizontal Flow (`C` key) & layout checks before PPTX.
  4. **Build PPTX**: use `pptxgenjs` with `bun` ([references/creating.md](references/creating.md)). Keep the build script beside the output `.pptx`.
- **Mock only**: produce Markdown/HTML storyboard + `render_mock.py` QA report and stop.
- **Round-trip collaboration**: use managed JS source blocks + `scid:` object names ([references/roundtrip.md](references/roundtrip.md)).

## 2. The Build Order (Non-Negotiable)

```
1. BUILD      deck structure + text + figures   (pptxgenjs or python-pptx)
2. PACKAGE    normalize + structure/text gate   (normalize_package.py → verify_deck.py)
3. EQUATIONS  inject LaTeX-derived native math  (scripts/add_equation.py)
4. VIDEO      normalize + embed videos          (scripts/add_video.py)
5. VISUAL QA  PowerPoint PDF → fresh-eyes audit (read-only! powerpoint_pdf_qa.py)
6. ANIMATE    transitions + shape animations    (scripts/animate.py)
7. VERIFY     structure/text checks, no render  (scripts/verify_deck.py)
```

### Invariant Rules

- **Never let LibreOffice re-save a deck** (destroys video, corrupts animations). LibreOffice is an approximate read-only fallback only when PowerPoint is unavailable; label such renders approximate and escalate to PowerPoint PDF export before judging slide quality.
- **Animations go in last**; after step 6 only structural verification (`verify_deck.py`, no rendering) is permitted. When deleting animated shapes from a template, remove stale `<p:timing>` references.
- **Design is not optional**: before building a deck a human will see, read `design-principles.md` and pick ONE profile in `design-profiles.md`. Plain black-on-white bullets and generic AI-slop styling both fail; the bar is the contact-sheet test (coherent system, varied rhythm, one claim and one dominant proof object per slide).
- **Native lists only**: never fake bullets/numbers with typed `"•"`/`"1."`/circled numbers or detached shapes.
- **16pt static text floor**: native slide body/table text `< 16pt` fails `verify_deck.py` unless explicitly listed in `--font-size-exceptions` ([references/text-readability.md](references/text-readability.md)).
- **No verbal gate pass**: only script exit code `0` / clean JSON counts as passing a gate ([references/qa-checklist.md](references/qa-checklist.md)).

## 3. Quick Reference (Scripts & References)

| Phase / Need | Command or Reference |
|---|---|
| Pre-build dialogue, bypass, `deck-profile.md`, Proof | [references/pre-build-dialogue.md](references/pre-build-dialogue.md) |
| Narrative & content plan / Japanese AI-slop filter | [references/content-planning.md](references/content-planning.md), [references/ai-smell-lexicon.md](references/ai-smell-lexicon.md) |
| HTML storyboard + browser layout/imbalance QA | `uv run scripts/build_mock.py plan.json --out mock` → `uv run scripts/render_mock.py mock/index.html --out mock/qa` ([references/html-mock.md](references/html-mock.md)) |
| Create / edit / template / existing deck | [references/creating.md](references/creating.md), [references/editing.md](references/editing.md), [references/template-following.md](references/template-following.md), [references/improving-existing-decks.md](references/improving-existing-decks.md) |
| Design system, layout rules, visual exhibits | [references/design-principles.md](references/design-principles.md), [references/design-profiles.md](references/design-profiles.md), [references/layout-rules.md](references/layout-rules.md), [references/visual-exhibits.md](references/visual-exhibits.md) |
| Japanese fonts, title reserve, 16pt exceptions | [references/text-readability.md](references/text-readability.md); `scripts/text_options.mjs`, `scripts/text_style.py` |
| Equations (LaTeX → OMML) / incremental derivation | `uv run scripts/add_equation.py`, `uv run scripts/reveal_equation.py` ([references/equations.md](references/equations.md)) |
| Video embed & completeness check | `uv run scripts/add_video.py`, `uv run scripts/check_video.py` ([references/video.md](references/video.md)) |
| Animations & transitions | `uv run scripts/animate.py` ([references/animations.md](references/animations.md)) |
| Safe rebuild / round-trip / manual edit capture | `scripts/safe_rebuild.py`, `scripts/sync_from_pptx.py`, `scripts/capture_edits.py` ([references/roundtrip.md](references/roundtrip.md), [references/capturing-manual-edits.md](references/capturing-manual-edits.md)) |
| Package normalize / clone / inspect / stale scan | `scripts/normalize_package.py`, `scripts/clone_slide.py`, `scripts/ingest_deck.py`, `scripts/dump_layout.py`, `scripts/extract_media.py`, `scripts/extract_paper_assets.py`, `scripts/scan_stale_terms.py` |
| Posters (A0/A1) | [references/poster.md](references/poster.md); `scripts/poster_check.py`, `scripts/poster_scaffold.mjs` |
| High-fidelity Visual QA (PowerPoint PDF) | `uv run scripts/powerpoint_pdf_qa.py deck.pptx --out qa/powerpoint-pdf --pdf-only` + subagent audit ([references/qa-checklist.md](references/qa-checklist.md)) |
| Final Verification | `uv run scripts/verify_deck.py deck.pptx [--font-size-exceptions exceptions.json]` |

## 4. Dependencies

- `uv` (Python scripts resolve deps via inline metadata) · `bun` + one-time `cd scripts/omml && bun install` · `pptxgenjs` (`bun add pptxgenjs`)
- Microsoft PowerPoint for Mac (high-fidelity Visual QA PDF) · `pypdfium2` (optional local raster) · LibreOffice (fallback only) · `ffmpeg`/`ffprobe` (video)

# Optional HTML storyboard

Use this helper for a self-contained browser preview and a Markdown outline from one JSON file. For custom HTML slides, write the page directly and inspect it in the browser. The scripts below depend on the bundled viewer markup.

## Workflow

```bash
uv run scripts/build_mock.py deck-plan.json --out mock
uv run scripts/render_mock.py mock/index.html --out mock/qa
```

Add `--overwrite` to the first command when regenerating. Open `mock/index.html` locally. Click a thumbnail to enlarge, use arrow keys to navigate and Esc to return. Checks (C) shows titles or IDs and any optional intensity badges. Use `mock/plan.md` for the story notes.

The renderer uses Chrome by default. Other options are `--channel msedge` and `--channel chromium` (installed Playwright Chromium). Inspect `overview-NN.png`, relevant `slide-NN.png` pages and `layout-report.json`. Review the sequence, evidence, legibility and anything marked as provisional. Stop here for a mock-only request.

## Source format

Use `assets/html-mock/example.json` as a runnable example, not a fixed story
structure. Its content is explicitly a display sample, not research evidence.

```json
{
  "title": "研究の進捗",
  "audience": "研究室のメンバー",
  "goal": "次に調べる条件を決める",
  "size": {"width": 10, "height": 5.625},
  "theme": {"body_pt": 18, "title_pt": 28},
  "slides": [{
    "id": "result",
    "layout": "figure",
    "title": "条件Aと条件Bでは緩和時間が異なる",
    "question": "どの条件を詳しく調べるべきか",
    "bridge": "差の原因を切り分けるため、次の比較を計画する",
    "omit": ["全試行の図は付録へ。主な比較を読める大きさで示すため。"],
    "blocks": [
      {"type": "figure", "src": "figures/comparison.png",
       "caption": "ここに実際の単位・条件・誤差の意味を記載する"},
      {"type": "text", "text": "ここに図から読み取れる範囲を記載する"}
    ]
  }]
}
```

This is a format illustration. Replace the hypothetical title and explanatory
text with verified content before using it in a real deck.

- Supply a deck `title`, nonempty `slides` and a unique stable `id` per slide. Each slide needs a title or content. Omit `blocks` for a centered title alone. Omit `title` for a page without a heading. Set `page_number: false` to hide numbering.
- Use `"layout": "full"` with a single figure for a full-page visual. The image fits without cropping. The optional title stays in Checks and Markdown. Page numbers default to off. Labels, captions and source lines occupy space if provided.
- Optional `claim`, `question`, `bridge`, `status` and `omit` (array of strings) appear only in Markdown. Optional `intensity` values (`strong`, `medium`, `quiet`) appear only in Checks.
- Physical `size.width/height` in inches and `theme.body_pt`, `title_pt`, `font_face`, `accent` (hex color) customize the preview. Defaults are 10 × 5.625 in, 18pt body, 28pt titles and Hiragino Sans. Small type prompts review. Source lines and page numbers use 12pt.
- Blocks: `text`/`placeholder` with `text`; `list` with `items`;
  `figure` with local `src`; `table` with `headers` and matching
  `rows`; `equation` with `latex`. All can have `label`, `caption`,
  and `source`. A written source is not automatically verified evidence.
- Image paths are relative to the input plan. Use the intended figure assets.
  LaTeX is converted to browser MathML; for unsupported LaTeX provide an
  equation `src` preview image while retaining the original `latex`.

## Layouts and fidelity

Available layouts: `cover`, `statement`, `figure`, `comparison`,
`process`, `table`, `equation`, `summary`, `free`, and `full`.
These are options, not a required sequence. Item counts are variable. The
figure/equation layouts put that evidence in the primary region and other
blocks beside it. Comparison/process columns follow the block count; if
they become too narrow, split the slide or choose another arrangement.

`free` blocks additionally have `x, y, w, h` in inches relative to the
content region's top-left (0.5in from the left, 1.45in from the top with a heading, 0.48in without).
The body ends 0.5in from the right and 0.48in from the bottom. This mode
supports individual arrangements without changing the shared viewer.

The HTML uses the chosen physical dimensions at 96 CSS px/in and point
sizes at 72pt/in. Only the whole canvas scales in the grid and the
enlarged view; the slide's internal layout does not reflow with window width.
Font fallback, line wrapping, MathML versus OMML, and native charts can still
render differently in PowerPoint. Figure text and overlapping objects need
visual inspection; browser geometry checks are not full visual certification.

The renderer checks title/content invasion, elements/text outside their
content region, image loading, and browser errors. It exits nonzero on those
findings, but still writes images and the report for diagnosis. Heuristic
findings (small type, text overlap in free layouts, column imbalance) go to `layout_warnings`:
they do not change the exit code, so read them in the report and judge them. The report's
source hash identifies the input version represented by this HTML.

## Existing sources and hand edits

If an existing build script or managed `deckSpec` is already the primary
source, derive the mock plan from that current source as a disposable view.
Revise the primary source, then regenerate the view. The bundled generator
reads JSON plans; it does not automatically interpret arbitrary build scripts.

For a new deck, let the PPTX build script read the plan's actual content;
do not retype independent copies. If the deck moves into the managed
round-trip workflow, follow [roundtrip.md](roundtrip.md), reconcile accepted
PowerPoint changes into that source, and refresh the mock from it.
Do not regenerate a hand-edited live deck from a stale pre-build JSON plan.
There is no browser-edit/source-sync or universal HTML-to-editable-PPTX
conversion in this helper.

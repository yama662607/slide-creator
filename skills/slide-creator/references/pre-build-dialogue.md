# Pre-Build Dialogue, Profile Persistence & Proof Gate

Before writing slide code for a new deck or major redesign, align with the user in the smallest number of turns so direction changes happen while they are still cheap. Skip this workflow for targeted edits on an existing deck.

## 1. Single-Batch Intake (Ask Only What Is Missing)

Ask missing items in **one compact batch** (never multi-turn drip-feeding):

1. **Audience & goal**: who is listening, what decision or understanding you want after the talk, and live talk vs. standalone handout.
2. **Visual direction / template**: existing `.pptx` template, desired profile (`academic` / `business` / `lecture` / `poster`), or visual reference. When offering color options, always pair hex codes with plain color names (e.g. `#1B365D (deep navy)`).
3. **Proof objects & media**: figures, charts, equations (LaTeX), embedded videos, or code/data that must appear.
4. **Motion / delivery**: static PDF/PPTX only vs. click animations / auto-play video.

## 2. Delegation & Non-Interactive Bypass

Respect explicit delegation without stalling:

- **Full delegation** ("おまかせ", "すぐ作って", "just build it") or **non-interactive / batch execution**: skip intake questions, pick sensible defaults from the task and genre profile, build directly, and **list all assumed defaults in the final summary**.
- **Partial delegation** (e.g. "内容は任せる" while visual/template is unspecified): generate the content autonomously, but still confirm the unspecified visual/format constraints if interactive.

## 3. First-Time Profile Persistence (`deck-profile.md`)

To avoid repeating the same setup questions across talks in the same lab or project:

- If a local `deck-profile.md` (in the project root or workspace) exists, read it and apply its defaults silently.
- On the first new deck in a workspace, offer to save the agreed defaults (profile, primary/accent colors with names, Japanese/Latin font pair, affiliation/footer style, default aspect ratio) into `deck-profile.md` for future decks.

## 4. Ghost Deck & Page Intensity Alignment

Before building slides, present the **Ghost Deck** (ordered list of action titles) together with each slide's **intensity (`strong` / `medium` / `quiet`)**:

- **`strong`** (2–3 slides per 10-slide deck; never two in a row): climax, headline result, or key takeaway.
- **`medium`** (majority of slides): core argument with one primary exhibit (figure, equation, or chart).
- **`quiet`**: agenda, section divider, comparison table, references, or backup.

Make this visible via the static HTML storyboard (`scripts/build_mock.py`), where the user can inspect the **Horizontal Flow (titles only)** and intensity rhythm before PPTX generation.

## 5. Proof Gate (1-Slide Early Visual Check)

For new decks of 5+ slides or major redesigns (unless in full-delegation mode):

1. Build **Cover + 1 representative content slide** (the trickiest layout: e.g. figure + equation or two-column exhibit) to full visual fidelity first.
2. Render and show the Proof frames to confirm typography, palette, density, and tone.
3. Only after Proof looks right, build the remaining slides in batches.

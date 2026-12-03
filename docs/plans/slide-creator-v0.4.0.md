# slide-creator v0.4.0 release plan

## Goal

Release the pre-build dialogue and storyboard-check updates made after v0.3.0
as one pinned version.

## Scope

- New `references/pre-build-dialogue.md`: single-batch intake, "おまかせ" /
  non-interactive bypass, `deck-profile.md` persistence, Ghost Deck with
  per-slide intensity (`strong` / `medium` / `quiet`), and a 1-slide Proof gate.
- SKILL.md reduced from 328 to about 70 lines: task routing plus invariant
  rules; detail lives in `references/`.
- HTML storyboard: a Checks view (button or `C` key) listing titles in order
  with intensity badges and a warning for consecutive `strong` slides;
  optional per-slide `intensity` in the plan.
- `render_mock.py` reports a heuristic two-column vertical imbalance as
  non-fatal `layout_warnings` (also printed to stderr).
- QA checklist: machine-gate discipline (no verbal gate pass), cross-slide
  consistency, split number/unit pairs, and template `<p:timing>` cleanup.
- Restored in references: font availability caveat for other machines.

## Verification

```bash
python scripts/generate_install_docs.py --check
python scripts/check_install_docs.py
python -m py_compile scripts/*.py skills/slide-creator/scripts/*.py
python -m unittest discover -s tests -p "test_*.py"
uv run tests/runtime_smoke.py
```

Also: `build_mock.py` + `render_mock.py` on the bundled example, and a browser
check of the Checks dialog.

## Release

Merge through a pull request, create the annotated `v0.4.0` tag on the merge
commit, and publish a GitHub release that points at the tag.

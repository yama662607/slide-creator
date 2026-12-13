#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright>=1.49"]
# ///
"""Export storyboard PNGs and inspect browser layout; requires Chrome or Chromium."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

INSPECT = """
() => {
  const issues = [];
  const warnings = [];
  const tolerance = 2;
  const check = (rect, bounds, message) => {
    if (rect.width && rect.height && (
      rect.left < bounds.left - tolerance || rect.right > bounds.right + tolerance ||
      rect.top < bounds.top - tolerance || rect.bottom > bounds.bottom + tolerance
    )) issues.push(message);
  };
  for (const slide of document.querySelectorAll(".page .slide")) {
    const id = slide.dataset.slideId;
    const body = slide.querySelector(".content");
    const bounds = body.getBoundingClientRect();
    const title = slide.querySelector(".heading");
    if (title) {
      const range = document.createRange();
      range.selectNodeContents(title.querySelector("h2"));
      for (const rect of range.getClientRects()) {
        check(rect, slide.getBoundingClientRect(), id + ": title outside slide");
        if (bounds.height && rect.bottom > bounds.top - tolerance) issues.push(id + ": title enters content area");
      }
    }
    for (const node of [title, body]) {
      if (node && node.offsetHeight && parseFloat(getComputedStyle(node.querySelector("h2") || node).fontSize) < 16 * 96 / 72 - .01) {
        warnings.push(id + ": review text below 16pt");
      }
    }
    const textAreas = [];
    for (const block of body.querySelectorAll(".block")) {
      const blockBounds = block.getBoundingClientRect();
      check(blockBounds, bounds, id + ": block outside content area");
      const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        if (!walker.currentNode.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(walker.currentNode);
        for (const rect of range.getClientRects()) {
          if (slide.classList.contains("layout-free")) {
            if (textAreas.some(([other, r]) => other !== block &&
                Math.min(r.right, rect.right) - Math.max(r.left, rect.left) > tolerance &&
                Math.min(r.bottom, rect.bottom) - Math.max(r.top, rect.top) > tolerance)) {
              warnings.push(id + ": text overlaps between blocks");
            }
            textAreas.push([block, rect]);
          }
          check(rect, bounds, id + ": text outside content area");
          check(rect, blockBounds, id + ": text outside its block");
        }
      }
      for (const img of block.querySelectorAll("img")) {
        if (!img.complete || !img.naturalWidth) issues.push(id + ": image failed to load");
        const imageRect = img.getBoundingClientRect();
        if (!imageRect.width || !imageRect.height) issues.push(id + ": image has zero area");
        check(imageRect, bounds, id + ": image outside content area");
      }
    }
    // Check two-column vertical imbalance: 2 side-by-side blocks where one column leaves >120px empty gap and <40% height of the other.
    const topBlocks = Array.from(body.children).filter(el => el.classList.contains("block"));
    if (topBlocks.length === 2) {
      const r0 = topBlocks[0].getBoundingClientRect();
      const r1 = topBlocks[1].getBoundingClientRect();
      const sideBySide = Math.abs(r0.left - r1.left) > Math.min(r0.width, r1.width) * 0.5;
      if (sideBySide) {
        const contentHeight = el => {
          const children = Array.from(el.children);
          if (!children.length) return el.getBoundingClientRect().height;
          const top = Math.min(...children.map(c => c.getBoundingClientRect().top));
          const bottom = Math.max(...children.map(c => c.getBoundingClientRect().bottom));
          return Math.max(0, bottom - top);
        };
        const h0 = contentHeight(topBlocks[0]);
        const h1 = contentHeight(topBlocks[1]);
        const taller = Math.max(h0, h1);
        const shorter = Math.min(h0, h1);
        if (taller > 200 && shorter / taller < 0.4 && (taller - shorter) > 120) {
          warnings.push(id + ": two-column vertical imbalance (" + Math.round(shorter) + "px vs " + Math.round(taller) + "px)");
        }
      }
    }
  }
  return { issues: [...new Set(issues)], warnings: [...new Set(warnings)] };
}
"""


def render_mock(source: Path, out: Path, channel: str = "chrome") -> dict:
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(channel=channel if channel != "chromium" else None)
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1)
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda message: errors.append(message.text) if message.type == "error" else None)
        page.goto(source.resolve().as_uri())
        page.evaluate("() => window.mockReady")
        page.wait_for_function("() => document.querySelector('.preview').clientWidth > 0")
        metadata = json.loads(page.locator("#mock-metadata").text_content())
        width, height = metadata["size"]["width"] * 96, metadata["size"]["height"] * 96
        page.set_viewport_size({"width": max(1440, math.ceil(width + 80)),
                                "height": max(1100, math.ceil(height + 80))})
        # Inspect and capture unscaled slides; scaling would hide small overflows.
        page.add_style_tag(content=".checks-fab{display:none}.overview{display:block}.page{width:var(--slide-w)!important}"
                                    ".page .slide{transform:none!important}")
        inspect_result = page.evaluate(INSPECT)
        issues = inspect_result["issues"]
        warnings = inspect_result["warnings"]
        slides = page.locator(".page .slide")
        for index in range(len(metadata["slide_ids"])):
            slides.nth(index).screenshot(path=str(out / f"slide-{index + 1:02d}.png"))
        page.reload()
        page.add_style_tag(content=".checks-fab{display:none}")
        page.evaluate("() => window.mockReady")
        page.set_viewport_size({"width": 1440, "height": 1100})
        for start in range(0, len(metadata["slide_ids"]), 9):
            page.evaluate("""start => {
              document.querySelectorAll(".page").forEach((item, index) => {
                item.style.display = index >= start && index < start + 9 ? "" : "none";
              });
              document.querySelectorAll(".preview").forEach(fit);
            }""", start)
            page.locator(".overview").screenshot(path=str(out / f"overview-{start // 9 + 1:02d}.png"))
        report = {**metadata, "layout_issues": issues, "layout_warnings": warnings, "browser_errors": errors,
                  "pages": len(metadata["slide_ids"]),
                  "page_images": [f"slide-{i + 1:02d}.png" for i in range(len(metadata["slide_ids"]))],
                  "overview_images": [f"overview-{i + 1:02d}.png" for i in range(
                      math.ceil(len(metadata["slide_ids"]) / 9))]}
        (out / "layout-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
        browser.close()
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--channel", default="chrome", choices=["chrome", "msedge", "chromium"])
    args = parser.parse_args()
    report = render_mock(args.html, args.out, args.channel)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    for warning in report["layout_warnings"]:
        print(f"WARNING: {warning}", file=sys.stderr)
    if report["layout_issues"] or report["browser_errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

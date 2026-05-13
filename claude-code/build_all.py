#!/usr/bin/env python3
"""
claude-code/build_all.py — Build all 7 Claude Code EPUB volumes.

Uses shared/ modules for EPUB building, link processing, and reporting.

Usage:
    cd claude-code
    python build_all.py
"""

import re
import sys
from pathlib import Path

_this_dir = str(Path(__file__).parent)
_parent_dir = str(Path(__file__).parent.parent)
sys.path.insert(0, _this_dir)
sys.path.insert(1, _parent_dir)

# Import root-level config (Claude Code config is at project root)
from config import (
    ALL_SLUGS,
    ASSETS_DIR,
    BUILD_REPORT,
    FALLBACK_EN_SLUGS,
    MARKDOWN_DIR,
    OUTPUT_DIR,
    STYLES_DIR,
    TITLE_MAP,
    VOLUMES,
)

from shared.epub_builder import build_volume
from shared.report import write_final_report


def main():
    print("=== Claude Code Full Build — 7 Volumes ===\n")

    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    Path(ASSETS_DIR).mkdir(parents=True, exist_ok=True)

    # Read fetch reports from build-report.md
    fetch_reports: list[dict] = []
    report_path = Path(BUILD_REPORT)
    if report_path.exists():
        text = report_path.read_text(encoding="utf-8")
        for line in text.split("\n"):
            m = re.match(r"- \*\*(.+?)\*\* — `(.+?)` — (.+)", line)
            if m:
                fetch_reports.append({
                    "title": m.group(1),
                    "slug": m.group(2),
                    "url_used": m.group(3),
                    "status": "success_zh" if "zh-CN" in m.group(3) else "fallback_en",
                })

    # Build volumes 02-06, then 00, then 01
    build_order = ["02", "03", "04", "05", "06", "01", "00"]
    vol_results: list[dict] = []
    for vid in build_order:
        try:
            result = build_volume(
                vid,
                volumes=VOLUMES,
                all_slugs=ALL_SLUGS,
                title_map=TITLE_MAP,
                fallback_en_slugs=FALLBACK_EN_SLUGS,
                markdown_dir=MARKDOWN_DIR,
                styles_dir=STYLES_DIR,
                output_dir=OUTPUT_DIR,
                assets_dir=ASSETS_DIR,
                docs_base="https://code.claude.com",
                book_title_template="Claude Code 中文文档 — {vol_name}",
                book_language="zh-CN",
                book_author="Anthropic (Claude Code Docs)",
                source_label="来源",
                fallback_notice_html='<p class="fallback-note">本章当前使用英文原文，暂无官方中文版。</p>',
            )
            vol_results.append(result)
        except Exception as e:
            print(f"\n  [ERR] Volume {vid} failed: {e}")
            vol_results.append({
                "vol_id": vid,
                "vol_name": VOLUMES[vid]["name"],
                "chapters": 0,
                "error": str(e),
            })

    vol_results.sort(key=lambda v: v["vol_id"])

    write_final_report(
        vol_results,
        fetch_reports,
        BUILD_REPORT,
        project_title="Claude Code 中文文档全量归档",
    )
    print("\n=== All done ===")


if __name__ == "__main__":
    main()

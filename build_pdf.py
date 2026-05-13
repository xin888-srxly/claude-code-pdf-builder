#!/usr/bin/env python3
"""
build_pdf.py — Convert cleaned Markdown files to a single test PDF via WeasyPrint.

Usage:
    cd claude-code-pdf-builder
    python build_pdf.py
"""

import os
import re
import sys
from pathlib import Path

# Ensure Homebrew libraries are findable (macOS + conda Python)
_HOMEBREW_LIB = "/opt/homebrew/lib"
if os.path.isdir(_HOMEBREW_LIB) and _HOMEBREW_LIB not in os.environ.get("DYLD_LIBRARY_PATH", ""):
    os.environ["DYLD_LIBRARY_PATH"] = _HOMEBREW_LIB

import markdown
from weasyprint import HTML

import config


def md_to_html_body(md_text: str) -> str:
    """Convert Markdown to HTML fragment."""
    # Use markdown with extensions for tables, code highlighting, etc.
    html = markdown.markdown(
        md_text,
        extensions=[
            "tables",
            "fenced_code",
            "codehilite",
            "toc",
            "smarty",
            "sane_lists",
        ],
        extension_configs={
            "codehilite": {"guess_lang": False, "noclasses": True},
        },
    )
    return html


def build_chapter_html(title: str, body_html: str, slug: str, source_url: str, fetch_date: str, language: str) -> str:
    """Wrap a chapter's HTML with proper structure."""
    lang_attr = "en" if language == "en" else "zh-CN"
    return f"""<div class="chapter" lang="{lang_attr}">
<h1>{title}</h1>
<div class="source-attr">
来源: {source_url} | 抓取日期: {fetch_date} | 语言: {language}
</div>
{body_html}
</div>
"""


def parse_md_header(md_text: str) -> dict:
    """Extract metadata from the Markdown header we wrote in fetch_docs.py."""
    meta = {"title": "", "source_url": "", "fetch_date": "", "language": ""}
    title_match = re.search(r'^# (.+)$', md_text, re.MULTILINE)
    if title_match:
        meta["title"] = title_match.group(1)
    url_match = re.search(r'来源: (.+?)\s*$', md_text, re.MULTILINE)
    if url_match:
        meta["source_url"] = url_match.group(1).strip()
    date_match = re.search(r'抓取日期: (.+?)\s*$', md_text, re.MULTILINE)
    if date_match:
        meta["fetch_date"] = date_match.group(1).strip()
    lang_match = re.search(r'语言: (.+?)\s*$', md_text, re.MULTILINE)
    if lang_match:
        meta["language"] = lang_match.group(1).strip()
    return meta


def strip_md_header(md_text: str) -> str:
    """Remove the metadata header block from Markdown."""
    # Remove lines starting with # title, > source, > date, > language, and blank lines after
    lines = md_text.split('\n')
    result = []
    in_header = True
    blank_count = 0
    for line in lines:
        if in_header:
            if line.startswith('# ') or line.startswith('> '):
                continue
            elif line.strip() == '':
                blank_count += 1
                if blank_count >= 2:
                    in_header = False
                continue
            else:
                in_header = False
                result.append(line)
        else:
            result.append(line)
    return '\n'.join(result)


def build_toc_html(chapters: list[dict]) -> str:
    """Build a Table of Contents page."""
    items = []
    for i, ch in enumerate(chapters, 1):
        items.append(f'<li>{ch["title"]}</li>')
    return f"""<div class="toc-page">
<h1>目录</h1>
<ul>
{"".join(items)}
</ul>
</div>
"""


def main():
    print("=== Claude Code PDF Builder (MVP) ===\n")

    md_dir = Path(config.MARKDOWN_DIR)
    css_path = Path(config.STYLES_DIR) / "pdf.css"
    output_path = Path(config.OUTPUT_DIR) / "test-claude-code-sample.pdf"

    if not css_path.exists():
        print(f"[ERR] CSS not found: {css_path}")
        sys.exit(1)

    # Collect and sort markdown files by page order
    chapters = []
    for page in sorted(config.MVP_PAGES, key=lambda p: p["order"]):
        md_file = md_dir / f"{page['slug']}.md"
        if not md_file.exists():
            print(f"[SKIP] {md_file.name} not found")
            continue

        md_text = md_file.read_text(encoding="utf-8")
        meta = parse_md_header(md_text)
        body_md = strip_md_header(md_text)
        body_html = md_to_html_body(body_md)

        chapter = {
            "title": meta["title"] or page["title"],
            "slug": page["slug"],
            "source_url": meta["source_url"] or f"{config.BASE_URL_ZH}/{page['slug']}",
            "fetch_date": meta["fetch_date"] or "unknown",
            "language": meta["language"] or "unknown",
            "body_html": body_html,
        }
        chapters.append(chapter)
        print(f"  [OK] {chapter['title']} ({len(body_html)} chars)")

    if not chapters:
        print("[ERR] No chapters to build. Run fetch_docs.py first.")
        sys.exit(1)

    print(f"\nBuilding PDF with {len(chapters)} chapters...")

    # Assemble full HTML
    css_content = css_path.read_text(encoding="utf-8")

    toc_html = build_toc_html(chapters)
    chapters_html = ""
    for ch in chapters:
        chapters_html += build_chapter_html(
            title=ch["title"],
            body_html=ch["body_html"],
            slug=ch["slug"],
            source_url=ch["source_url"],
            fetch_date=ch["fetch_date"],
            language=ch["language"],
        )

    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>Claude Code 文档 (样张)</title>
<style>
{css_content}
</style>
</head>
<body>
<div class="cover">
<h1 style="font-size: 28pt; text-align: center; margin-top: 200pt; margin-bottom: 12pt;">
Claude Code 中文文档
</h1>
<p style="text-align: center; font-size: 14pt; color: #666;">
测试样张 — MVP 验证
</p>
<p style="text-align: center; font-size: 11pt; color: #999; margin-top: 40pt;">
包含: 概述 / 快速入门 / 最佳实践
</p>
</div>
{toc_html}
{chapters_html}
</body>
</html>"""

    # Save combined HTML for inspection
    combined_html_path = Path(config.OUTPUT_DIR) / "test-combined.html"
    combined_html_path.write_text(full_html, encoding="utf-8")
    print(f"  [save] {combined_html_path}")

    # Generate PDF
    try:
        html = HTML(string=full_html, base_url=str(Path.cwd()))
        html.write_pdf(output_path)
        print(f"  [PDF]  {output_path} ({output_path.stat().st_size / 1024:.1f} KB)")
    except Exception as e:
        print(f"  [ERR] WeasyPrint failed: {e}")
        print("  Hint: install WeasyPrint system deps — see README.md")
        sys.exit(1)

    print("\nDone. Open the PDF and verify:")
    print("  - Chinese font clarity")
    print("  - Code block wrapping")
    print("  - Table layout")
    print("  - Chapter page breaks")
    print("  - Table of contents")
    print("  - Header (chapter title) / Footer (page number)")
    print("  - MarginNote4 import compatibility")


if __name__ == "__main__":
    main()

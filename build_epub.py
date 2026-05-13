#!/usr/bin/env python3
"""
build_epub.py — Convert cleaned Markdown files to EPUB with internal linking and h2 TOC.

Usage:
    cd claude-code-pdf-builder
    python build_epub.py
"""

import re
import uuid
from pathlib import Path

import markdown
from ebooklib import epub

import config

DOCS_BASE = "https://code.claude.com"


# ---------- link processing ----------

def get_epub_slugs() -> set[str]:
    """Get all slugs that will be in the EPUB."""
    return {p["slug"] for p in config.PAGES}


def classify_link(href: str, epub_slugs: set[str]) -> tuple[str, str]:
    """Classify a link as internal or external, return (resolved_href, type).

    Returns type: 'internal', 'external', or 'unchanged'.
    """
    # Match /docs/zh-CN/{slug} or /docs/en/{slug} with optional #anchor
    m = re.match(r'^/docs/(?:zh-CN|en)/([^#/\s]+)(.*)', href)
    if m:
        slug = m.group(1)
        anchor = m.group(2)  # includes #anchor if present
        if slug in epub_slugs:
            return f"{slug}.xhtml{anchor}", "internal"
        else:
            return f"{DOCS_BASE}{href}", "external"

    # Already absolute URL
    if href.startswith("http://") or href.startswith("https://"):
        return href, "external"

    # Non-docs relative links (e.g. vscode:extension/..., mailto:...)
    return href, "unchanged"


def process_links_in_md(md_text: str, epub_slugs: set[str]) -> tuple[str, dict]:
    """Process all links in Markdown. Returns (processed_md, link_stats)."""
    stats = {"internal": 0, "external": 0, "unchanged": 0}

    def replace_link(m: re.Match) -> str:
        full_match = m.group(0)
        link_text = m.group(1)
        link_href = m.group(2)

        resolved, link_type = classify_link(link_href, epub_slugs)
        stats[link_type] = stats.get(link_type, 0) + 1

        if link_type == "external":
            return f"[{link_text} ↗]({resolved})"
        elif link_type == "internal":
            return f"[{link_text}]({resolved})"
        else:
            return full_match

    # Match [text](href) — handle hrefs that start with / or http
    processed = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_link, md_text)
    return processed, stats


def process_links_in_html(html: str, epub_slugs: set[str]) -> tuple[str, dict]:
    """Process links in already-generated HTML. Returns (processed_html, link_stats)."""
    stats = {"internal": 0, "external": 0, "unchanged": 0}

    def replace_html_link(m: re.Match) -> str:
        full = m.group(0)
        href = m.group(1)
        text = m.group(2)

        resolved, link_type = classify_link(href, epub_slugs)
        stats[link_type] = stats.get(link_type, 0) + 1

        if link_type == "external":
            css_class = ' class="external-link"'
            if " ↗" not in text:
                text = text.rstrip("</") + " ↗</"
                # Actually let's be cleaner
                text = m.group(2) + " ↗"
            return f'<a{css_class} href="{resolved}">{text}</a>'
        elif link_type == "internal":
            return f'<a href="{resolved}">{m.group(2)}</a>'
        else:
            return full

    # Match <a href="...">text</a>
    processed = re.sub(r'<a href="([^"]+)">(.*?)</a>', replace_html_link, html)
    return processed, stats


# ---------- h2 extraction ----------

def extract_h2_toc_entries(html: str, chapter_file: str) -> list[epub.Link]:
    """Extract h2 headings from HTML and create TOC entries."""
    entries = []
    for m in re.finditer(r'<h2[^>]*id="([^"]*)"[^>]*>(.*?)</h2>', html, re.DOTALL):
        h2_id = m.group(1)
        h2_title = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if h2_title and h2_id:
            entries.append(epub.Link(
                href=f"{chapter_file}#{h2_id}",
                title=h2_title,
                uid=f"h2-{h2_id}",
            ))
    return entries


def ensure_h2_ids(html: str) -> str:
    """Add id attributes to h2 tags that don't have them."""
    counter = 0
    def add_id(m: re.Match) -> str:
        nonlocal counter
        tag = m.group(0)
        if 'id=' in tag:
            return tag
        counter += 1
        slug = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        slug = re.sub(r'[^\w一-鿿]+', '-', slug).strip('-').lower()
        if not slug:
            slug = f"h2-{counter}"
        return f'<h2 id="{slug}">{m.group(1)}</h2>'

    return re.sub(r'<h2>(.*?)</h2>', add_id, html, flags=re.DOTALL)


# ---------- markdown conversion ----------

def md_to_html(md_text: str) -> str:
    """Convert Markdown to HTML with toc extension for heading IDs."""
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc", "smarty", "sane_lists"],
    )


# ---------- header parsing ----------

def parse_md_header(md_text: str) -> dict:
    meta = {"title": "", "source_url": "", "fetch_date": "", "language": ""}
    m = re.search(r'^# (.+)$', md_text, re.MULTILINE)
    if m:
        meta["title"] = m.group(1)
    m = re.search(r'来源: (.+?)\s*$', md_text, re.MULTILINE)
    if m:
        meta["source_url"] = m.group(1).strip()
    m = re.search(r'抓取日期: (.+?)\s*$', md_text, re.MULTILINE)
    if m:
        meta["fetch_date"] = m.group(1).strip()
    m = re.search(r'语言: (.+?)\s*$', md_text, re.MULTILINE)
    if m:
        meta["language"] = m.group(1).strip()
    return meta


def strip_md_header(md_text: str) -> str:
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


# ---------- build report ----------

def write_build_report(chapter_stats: list[dict], total_internal: int, total_external: int):
    from datetime import datetime, timezone
    fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "# Build Report\n",
        f"**Date:** {fetch_date}\n",
        f"**Output:** output/01-claude-code-core-learning.zh-CN.epub\n",
    ]

    success_zh = [c for c in chapter_stats if c["status"] == "success_zh"]
    fallback_en = [c for c in chapter_stats if c["status"] == "fallback_en"]
    failed = [c for c in chapter_stats if c["status"] == "failed"]

    lines.append(f"\n## Summary\n")
    lines.append(f"| Metric | Value |")
    lines.append(f"|--------|-------|")
    lines.append(f"| Pages requested | {len(chapter_stats)} |")
    lines.append(f"| Chinese (zh-CN) success | {len(success_zh)} |")
    lines.append(f"| Fallback to English | {len(fallback_en)} |")
    lines.append(f"| Failed / Skipped | {len(failed)} |")
    lines.append(f"| Total internal links | {total_internal} |")
    lines.append(f"| Total external links | {total_external} |")

    lines.append(f"\n## Per-Page Stats\n")
    lines.append(f"| Page | Language | Characters | Internal Links | External Links |")
    lines.append(f"|------|----------|-----------|---------------|---------------|")
    for c in sorted(chapter_stats, key=lambda x: x.get("order", 0)):
        lang = "zh-CN" if c["status"] == "success_zh" else "en" if c["status"] == "fallback_en" else "FAIL"
        lines.append(f"| {c['title']} | {lang} | {c.get('chars', 0):,} | {c.get('internal_links', 0)} | {c.get('external_links', 0)} |")

    if success_zh:
        lines.append(f"\n## Chinese Pages (success)\n")
        for c in success_zh:
            lines.append(f"- **{c['title']}** — `{c['slug']}` — {c.get('url', '')}")

    if fallback_en:
        lines.append(f"\n## Fallback to English\n")
        for c in fallback_en:
            lines.append(f"- **{c['title']}** — `{c['slug']}` — {c.get('url', '')}")

    if failed:
        lines.append(f"\n## Failed / Skipped\n")
        for c in failed:
            lines.append(f"- **{c['title']}** — `{c['slug']}` — {c.get('url', '')} — Reason: {c.get('reason', 'unknown')}")

    Path(config.BUILD_REPORT).write_text("\n".join(lines), encoding="utf-8")
    print(f"\n  [report] {config.BUILD_REPORT}")


# ---------- image placeholder ----------

def download_images():
    """Placeholder for future image downloading. Creates assets directory."""
    assets = Path(config.ASSETS_DIR)
    assets.mkdir(parents=True, exist_ok=True)
    # Future: scan markdown for image URLs, download to assets/images/


# ---------- main ----------

def main():
    print("=== Claude Code EPUB Builder — Phase 1 Core Learning ===\n")

    md_dir = Path(config.MARKDOWN_DIR)
    css_path = Path(config.STYLES_DIR) / "epub.css"
    output_path = Path(config.OUTPUT_DIR) / "01-claude-code-core-learning.zh-CN.epub"

    if not css_path.exists():
        print(f"[ERR] CSS not found: {css_path}")
        return

    css_content = css_path.read_text(encoding="utf-8")
    epub_slugs = get_epub_slugs()

    # Create book
    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid4()))
    book.set_title("Claude Code 中文文档 — 核心学习版")
    book.set_language("zh-CN")
    book.add_author("Anthropic (Claude Code Docs)")
    book.add_metadata("DC", "description",
        "Claude Code 中文官方文档核心学习版，涵盖 CLI 使用、配置、扩展、Hooks、MCP 等 26 篇文档。")

    # CSS
    style = epub.EpubItem(
        uid="style", file_name="style/default.css",
        media_type="text/css", content=css_content,
    )
    book.add_item(style)

    # Image placeholder
    download_images()

    # Build chapters
    chapters = []
    toc_tree = []
    chapter_stats = []
    total_internal = 0
    total_external = 0

    for page in sorted(config.PAGES, key=lambda p: p["order"]):
        slug = page["slug"]
        md_file = md_dir / f"{slug}.md"

        stat_entry = {
            "slug": slug,
            "title": page["title"],
            "order": page["order"],
            "status": "failed",
            "chars": 0,
            "internal_links": 0,
            "external_links": 0,
            "url": f"{config.BASE_URL_ZH}/{slug}",
            "reason": "",
        }

        if not md_file.exists():
            stat_entry["reason"] = "markdown file not found"
            chapter_stats.append(stat_entry)
            print(f"  [SKIP] {page['title']} — no markdown file")
            continue

        try:
            md_text = md_file.read_text(encoding="utf-8")
            meta = parse_md_header(md_text)
            body_md = strip_md_header(md_text)

            # Process links in Markdown before HTML conversion
            processed_md, link_stats = process_links_in_md(body_md, epub_slugs)
            body_html = md_to_html(processed_md)

            # Ensure h2 tags have IDs for TOC anchoring
            body_html = ensure_h2_ids(body_html)

            # Also process any links that survived markdown conversion
            body_html, html_link_stats = process_links_in_html(body_html, epub_slugs)

            # Merge link stats
            link_stats["internal"] += html_link_stats.get("internal", 0)
            link_stats["external"] += html_link_stats.get("external", 0)

            title = meta["title"] or page["title"]
            source_line = (
                f'<p class="source-attr">'
                f'来源: {meta.get("source_url", "")} | '
                f'{meta.get("fetch_date", "")} | '
                f'{meta.get("language", "")}'
                f'</p>'
            )

            chapter_file = f"{slug}.xhtml"
            chapter = epub.EpubHtml(
                title=title, file_name=chapter_file, lang="zh-CN",
            )
            chapter.content = f'<html><body><h1>{title}</h1>{source_line}{body_html}</body></html>'
            chapter.add_item(style)

            book.add_item(chapter)
            chapters.append(chapter)

            # Build TOC with h2 sub-entries
            h2_entries = extract_h2_toc_entries(chapter.content, chapter_file)
            if h2_entries:
                toc_tree.append((chapter, h2_entries))
            else:
                toc_tree.append(chapter)

            # Stats
            stat_entry["status"] = "success_zh" if meta.get("language") == "zh-CN" else "fallback_en"
            stat_entry["chars"] = len(body_md)
            stat_entry["internal_links"] = link_stats["internal"]
            stat_entry["external_links"] = link_stats["external"]
            stat_entry["url"] = meta.get("source_url", "")
            total_internal += link_stats["internal"]
            total_external += link_stats["external"]

            print(f"  [OK] {title} ({len(body_md):,} chars, {link_stats['internal']} int / {link_stats['external']} ext links)")

        except Exception as e:
            stat_entry["reason"] = str(e)
            print(f"  [ERR] {page['title']}: {e}")

        chapter_stats.append(stat_entry)

    if not chapters:
        print("[ERR] No chapters built. Run fetch_docs.py first.")
        return

    # TOC & navigation
    book.toc = toc_tree
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = ["nav"] + chapters

    # Write
    epub.write_epub(str(output_path), book)
    size_kb = output_path.stat().st_size / 1024
    print(f"\n  [EPUB] {output_path} ({size_kb:.1f} KB)")

    # Build report
    write_build_report(chapter_stats, total_internal, total_external)

    print(f"\nDone. {len(chapters)} chapters, {total_internal} internal links, {total_external} external links.")


if __name__ == "__main__":
    main()

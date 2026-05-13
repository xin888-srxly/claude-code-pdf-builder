#!/usr/bin/env python3
"""
fetch_docs.py — Fetch Claude Code Chinese docs, clean HTML, output Markdown.

Usage:
    cd claude-code-pdf-builder
    python fetch_docs.py
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

import config

FETCH_DATE = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

# ---------- helpers ----------

def ensure_dirs():
    for d in [config.CACHE_DIR, config.MARKDOWN_DIR, config.OUTPUT_DIR]:
        Path(d).mkdir(parents=True, exist_ok=True)


def fetch_page(url: str, slug: str) -> tuple[str | None, str]:
    """Fetch a URL. Returns (html_or_None, status_label)."""
    cache_file = Path(config.CACHE_DIR) / f"{slug}.html"
    if cache_file.exists():
        print(f"  [cache] {slug}")
        return cache_file.read_text(encoding="utf-8"), "cache_hit"

    try:
        resp = requests.get(url, timeout=30, headers={
            "User-Agent": "claude-code-pdf-builder/0.1 (+https://github.com/example)"
        })
        if resp.status_code == 200:
            cache_file.write_text(resp.text, encoding="utf-8")
            print(f"  [OK]    {url}")
            return resp.text, "success"
        else:
            print(f"  [{resp.status_code}] {url}")
            return None, f"http_{resp.status_code}"
    except Exception as e:
        print(f"  [ERR]   {url}: {e}")
        return None, f"error: {e}"


def is_chinese_content(html: str) -> bool:
    """Heuristic: check if the page contains significant Chinese characters."""
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    total_chars = len(text.strip())
    if total_chars == 0:
        return False
    return chinese_chars / max(total_chars, 1) > 0.05  # >5% Chinese


def extract_main_content(html: str) -> str:
    """Extract the main documentation content from Mintlify HTML."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove noise elements globally
    for tag in soup.find_all(["nav", "footer", "header", "aside", "script", "style", "noscript"]):
        tag.decompose()

    # Find the mdx-content div — this is Mintlify's main article body
    content = soup.find(class_="mdx-content")
    if content is None:
        # Fallback: try article, main, or first prose div
        content = (
            soup.find("article")
            or soup.find("main")
            or soup.find(class_=re.compile(r"\bprose\b"))
        )
    if content is None:
        content = soup.find("body") or soup

    # Remove leftover noise inside content
    for sel in [
        "[class*=sidebar]", "[class*=Sidebar]",
        "[class*=breadcrumb]", "[class*=Breadcrumb]",
        "[class*=feedback]", "[class*=Feedback]",
        "[class*=copy-button]", "[class*=CopyButton]",
        "[class*=pagination]", "[class*=Pagination]",
        "[class*=cookie]", "[class*=Cookie]",
        "[class*=NextAuth]",
        "[class*=_generated_]",
        "[class*=not-prose]",       # Mintlify "on this page" nav
        "[class*=sr-only]",         # Screen reader only (hidden index callout)
        "[class*=tablist]",         # Tab switcher chrome
        "[class*=tab-panel]",       # Unused tab panels
    ]:
        for el in content.select(sel):
            el.decompose()

    # Remove Documentation Index callout
    for blockquote in content.find_all("blockquote"):
        bq_text = blockquote.get_text()
        if "Documentation Index" in bq_text or "llms.txt" in bq_text:
            blockquote.decompose()

    # Clean heading anchors: Mintlify adds [​](#anchor) inside headings
    for a_tag in content.find_all("a", href=True):
        href = a_tag.get("href", "")
        if href.startswith("#") and len(a_tag.get_text(strip=True)) <= 1:
            a_tag.decompose()

    # Remove empty links
    for a_tag in content.find_all("a"):
        if not a_tag.get_text(strip=True):
            a_tag.decompose()

    return str(content)


def html_to_markdown(html_fragment: str) -> str:
    """Convert HTML fragment to clean Markdown."""
    options = {
        "heading_style": "atx",
        "bullets": "-",
        "code_language": "",
        "strip": ["img"],
    }
    text = md(html_fragment, **options)

    # Remove Mintlify heading anchor artifacts: ## [​](#...) heading text
    text = re.sub(r'(#{1,6})\s*\[​?\]\([^)]*\)\s*', r'\1 ', text)

    # Remove navigation residue lines
    noise_patterns = [
        r'^\[Claude Code Docs home page\].*$',
        r'^简体中文$',
        r'^搜索\.\.\..*$',
        r'^⌘K.*$',
        r'^Navigation$',
        r'^在此页面$',
        r'^快速开始$',
        r'^快速开始\[.*\]\[.*\].*$',
        r'^\[快速开始\].*$',
    ]
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        skip = False
        for pat in noise_patterns:
            if re.match(pat, line.strip()):
                skip = True
                break
        if not skip:
            cleaned.append(line)
    text = '\n'.join(cleaned)

    # Remove long navigation link chains (sidebar links on one line)
    text = re.sub(r'\[快速开始\]\(.*?\)\[.*?\]\(.*?\)', '', text)

    # Collapse excessive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' *\n', '\n', text)
    text = text.strip()
    return text


def process_page(page_cfg: dict) -> dict:
    """Fetch, clean, and save one page. Returns a report dict."""
    slug = page_cfg["slug"]
    title = page_cfg["title"]
    report = {
        "slug": slug,
        "title": title,
        "status": "unknown",
        "url_used": "",
        "language": "",
    }

    safe_slug = slug.replace("/", "-")
    # Try Chinese first
    zh_url = f"{config.BASE_URL_ZH}/{slug}"
    html, status = fetch_page(zh_url, f"zh-{safe_slug}")

    if html and is_chinese_content(html):
        report["status"] = "success_zh"
        report["url_used"] = zh_url
        report["language"] = "zh-CN"
    else:
        # Fallback to English
        en_url = f"{config.BASE_URL_EN}/{slug}"
        html_en, status_en = fetch_page(en_url, f"en-{safe_slug}")
        if html_en:
            html = html_en
            report["status"] = "fallback_en"
            report["url_used"] = en_url
            report["language"] = "en"
        else:
            report["status"] = "failed"
            report["url_used"] = f"{zh_url} (tried) / {en_url} (failed)"
            return report

    # Extract and convert
    content_html = extract_main_content(html)
    markdown = html_to_markdown(content_html)

    # Prepend metadata header
    header = (
        f"# {title}\n\n"
        f"> 来源: {report['url_used']}  \n"
        f"> 抓取日期: {FETCH_DATE}  \n"
        f"> 语言: {report['language']}\n\n"
    )
    markdown = header + markdown

    # Save
    md_path = Path(config.MARKDOWN_DIR) / f"{safe_slug}.md"
    md_path.write_text(markdown, encoding="utf-8")
    print(f"  [save]  {md_path} ({len(markdown)} chars)")

    return report


def write_build_report(reports: list[dict]):
    """Write build-report.md with fetch results."""
    lines = [
        "# Build Report\n",
        f"**Date:** {FETCH_DATE}\n",
        f"**Pages requested:** {len(reports)}\n",
    ]

    success_zh = [r for r in reports if r["status"] == "success_zh"]
    fallback_en = [r for r in reports if r["status"] == "fallback_en"]
    failed = [r for r in reports if r["status"] == "failed"]

    lines.append(f"\n## Summary\n")
    lines.append(f"| Category | Count |")
    lines.append(f"|----------|-------|")
    lines.append(f"| Chinese (zh-CN) success | {len(success_zh)} |")
    lines.append(f"| Fallback to English | {len(fallback_en)} |")
    lines.append(f"| Failed | {len(failed)} |")

    if success_zh:
        lines.append(f"\n## Chinese Pages (success)\n")
        for r in success_zh:
            lines.append(f"- **{r['title']}** — `{r['slug']}` — {r['url_used']}")

    if fallback_en:
        lines.append(f"\n## Fallback to English\n")
        for r in fallback_en:
            lines.append(f"- **{r['title']}** — `{r['slug']}` — {r['url_used']}")

    if failed:
        lines.append(f"\n## Failed\n")
        for r in failed:
            lines.append(f"- **{r['title']}** — `{r['slug']}` — {r['url_used']}")

    Path(config.BUILD_REPORT).write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[report] {config.BUILD_REPORT}")


# ---------- main ----------

def main():
    slugs = config.ALL_SLUGS
    print(f"=== Claude Code Docs Fetcher (Full) ===\n")
    print(f"Fetch date: {FETCH_DATE}")
    print(f"Pages: {len(slugs)}\n")

    ensure_dirs()
    reports = []
    for i, slug in enumerate(slugs, 1):
        page = {"slug": slug, "title": slug, "order": i}
        print(f"[{i}/{len(slugs)}] {slug}")
        try:
            report = process_page(page)
        except Exception as e:
            report = {"slug": slug, "title": slug, "status": "failed", "url_used": "", "language": "", "reason": str(e)}
            print(f"  [ERR] {e}")
        reports.append(report)
        print()

    write_build_report(reports)
    print("Done.\n")


if __name__ == "__main__":
    main()

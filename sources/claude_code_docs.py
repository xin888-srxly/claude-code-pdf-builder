"""Claude Code documentation source — wraps fetch_docs.py logic."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

import config
from .base import Asset, ContentSource, MarkdownFile, SourceMetadata

FETCH_DATE = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _ensure_dirs():
    for d in [config.CACHE_DIR, config.MARKDOWN_DIR, config.OUTPUT_DIR]:
        Path(d).mkdir(parents=True, exist_ok=True)


def _fetch_page(url: str, slug: str) -> Tuple[Optional[str], str]:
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
        print(f"  [{resp.status_code}] {url}")
        return None, f"http_{resp.status_code}"
    except Exception as e:
        print(f"  [ERR]   {url}: {e}")
        return None, f"error: {e}"


def _is_chinese_content(html: str) -> bool:
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    chinese_chars = len(re.findall(r'[一-鿿]', text))
    total_chars = len(text.strip())
    if total_chars == 0:
        return False
    return chinese_chars / max(total_chars, 1) > 0.05


def _extract_main_content(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(["nav", "footer", "header", "aside", "script", "style", "noscript"]):
        tag.decompose()
    content = soup.find(class_="mdx-content")
    if content is None:
        content = (
            soup.find("article")
            or soup.find("main")
            or soup.find(class_=re.compile(r"\bprose\b"))
        )
    if content is None:
        content = soup.find("body") or soup
    for sel in [
        "[class*=sidebar]", "[class*=Sidebar]",
        "[class*=breadcrumb]", "[class*=Breadcrumb]",
        "[class*=feedback]", "[class*=Feedback]",
        "[class*=copy-button]", "[class*=CopyButton]",
        "[class*=pagination]", "[class*=Pagination]",
        "[class*=cookie]", "[class*=Cookie]",
        "[class*=NextAuth]",
        "[class*=_generated_]",
        "[class*=not-prose]",
        "[class*=sr-only]",
        "[class*=tablist]",
        "[class*=tab-panel]",
    ]:
        for el in content.select(sel):
            el.decompose()
    for blockquote in content.find_all("blockquote"):
        bq_text = blockquote.get_text()
        if "Documentation Index" in bq_text or "llms.txt" in bq_text:
            blockquote.decompose()
    for a_tag in content.find_all("a", href=True):
        href = a_tag.get("href", "")
        if href.startswith("#") and len(a_tag.get_text(strip=True)) <= 1:
            a_tag.decompose()
    for a_tag in content.find_all("a"):
        if not a_tag.get_text(strip=True):
            a_tag.decompose()
    return str(content)


def _html_to_markdown(html_fragment: str) -> str:
    options = {
        "heading_style": "atx",
        "bullets": "-",
        "code_language": "",
        "strip": ["img"],
    }
    text = md(html_fragment, **options)
    text = re.sub(r'(#{1,6})\s*\[​?\]\([^)]*\)\s*', r'\1 ', text)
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
    text = re.sub(r'\[快速开始\]\(.*?\)\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' *\n', '\n', text)
    return text.strip()


def _process_slug(slug: str) -> MarkdownFile:
    safe_slug = slug.replace("/", "-")
    title = config.TITLE_MAP.get(slug, slug)

    zh_url = f"{config.BASE_URL_ZH}/{slug}"
    html, _ = _fetch_page(zh_url, f"zh-{safe_slug}")
    language = "zh-CN"
    url_used = zh_url

    if not html or not _is_chinese_content(html):
        en_url = f"{config.BASE_URL_EN}/{slug}"
        html_en, _ = _fetch_page(en_url, f"en-{safe_slug}")
        if html_en:
            html = html_en
            language = "en"
            url_used = en_url
        else:
            html = None

    if html:
        content_html = _extract_main_content(html)
        body = _html_to_markdown(content_html)
    else:
        body = f"> Failed to fetch {slug}"

    header = (
        f"# {title}\n\n"
        f"> 来源: {url_used}  \n"
        f"> 抓取日期: {FETCH_DATE}  \n"
        f"> 语言: {language}\n\n"
    )
    markdown_body = header + body

    md_path = Path(config.MARKDOWN_DIR) / f"{safe_slug}.md"
    md_path.write_text(markdown_body, encoding="utf-8")
    print(f"  [save]  {md_path} ({len(markdown_body)} chars)")

    return MarkdownFile(
        slug=slug,
        title=title,
        source="claude-code-docs",
        tags=[],
        created_at=FETCH_DATE,
        body=markdown_body,
    )


def _write_build_report(results: List[Dict]):
    lines = [
        "# Build Report\n",
        f"**Date:** {FETCH_DATE}\n",
        f"**Pages requested:** {len(results)}\n",
    ]
    success_zh = [r for r in results if r["status"] == "success_zh"]
    fallback_en = [r for r in results if r["status"] == "fallback_en"]
    failed = [r for r in results if r["status"] == "failed"]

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


class ClaudeDocsSource(ContentSource):
    """Fetches Claude Code documentation from code.claude.com."""

    def fetch(self, since: Optional[datetime] = None) -> List[MarkdownFile]:
        slugs = config.ALL_SLUGS
        print(f"=== Claude Code Docs Fetcher (Full) ===\n")
        print(f"Fetch date: {FETCH_DATE}")
        print(f"Pages: {len(slugs)}\n")

        _ensure_dirs()
        results: List[Dict] = []
        files: List[MarkdownFile] = []

        for i, slug in enumerate(slugs, 1):
            print(f"[{i}/{len(slugs)}] {slug}")
            try:
                mf = _process_slug(slug)
                lang = "zh-CN" if not _is_fallback(slug) else "en"
                if "Failed to fetch" in mf.body:
                    status = "failed"
                else:
                    status = "success_zh" if lang == "zh-CN" else "fallback_en"
                results.append({
                    "slug": slug,
                    "title": mf.title,
                    "status": status,
                    "url_used": f"{config.BASE_URL_ZH}/{slug}",
                })
                files.append(mf)
            except Exception as e:
                print(f"  [ERR] {e}")
                results.append({
                    "slug": slug,
                    "title": slug,
                    "status": "failed",
                    "url_used": "",
                })
            print()

        _write_build_report(results)
        print("Done.\n")
        return files

    def metadata(self) -> SourceMetadata:
        return SourceMetadata(
            name="Claude Code Docs",
            description="Chinese and English documentation from code.claude.com",
            last_updated=FETCH_DATE,
        )

    def slug(self) -> str:
        return "claude-code-docs"


def _is_fallback(slug: str) -> bool:
    return slug in config.FALLBACK_EN_SLUGS

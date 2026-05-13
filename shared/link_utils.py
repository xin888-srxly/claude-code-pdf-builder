"""Shared link classification and processing utilities."""

import re


def classify_link(
    href: str,
    epub_slugs: set[str],
    docs_base: str,
    url_pattern: str = r"^/docs/(?:zh-CN|en)/([^#/\s]+)(.*)",
) -> tuple[str, str]:
    """Classify a link as internal, external, or unchanged.

    Args:
        href: The link URL.
        epub_slugs: Set of slugs included in this EPUB.
        docs_base: Base URL for the documentation site (e.g. "https://code.claude.com").
        url_pattern: Regex pattern to match internal doc URLs.

    Returns:
        (resolved_url, link_type) where link_type is "internal", "external", or "unchanged".
    """
    m = re.match(url_pattern, href)
    if m:
        slug = m.group(1)
        anchor = m.group(2)
        if slug in epub_slugs:
            return f"{slug.replace('/', '-')}.xhtml{anchor}", "internal"
        return f"{docs_base}/{slug}{anchor}", "external"
    if href.startswith("http://") or href.startswith("https://"):
        return href, "external"
    return href, "unchanged"


def process_links_in_md(
    md_text: str,
    epub_slugs: set[str],
    docs_base: str,
    url_pattern: str = r"^/docs/(?:zh-CN|en)/([^#/\s]+)(.*)",
) -> tuple[str, dict[str, int]]:
    """Process all Markdown links, routing internal ones to .xhtml.

    Returns (processed_text, stats) where stats has keys internal/external/unchanged.
    """
    stats: dict[str, int] = {"internal": 0, "external": 0, "unchanged": 0}

    def replace_link(m: re.Match) -> str:
        href = m.group(2)
        resolved, lt = classify_link(href, epub_slugs, docs_base, url_pattern)
        stats[lt] = stats.get(lt, 0) + 1
        if lt == "external":
            return f"[{m.group(1)} ↗]({resolved})"
        return f"[{m.group(1)}]({resolved})"

    processed = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, md_text)
    return processed, stats


def process_links_in_html(
    html: str,
    epub_slugs: set[str],
    docs_base: str,
    url_pattern: str = r"^/docs/(?:zh-CN|en)/([^#/\s]+)(.*)",
) -> tuple[str, dict[str, int]]:
    """Process links in already-rendered HTML, adding classes to external links."""
    stats: dict[str, int] = {"internal": 0, "external": 0, "unchanged": 0}

    def replace_link(m: re.Match) -> str:
        href = m.group(1)
        text = m.group(2)
        resolved, lt = classify_link(href, epub_slugs, docs_base, url_pattern)
        stats[lt] = stats.get(lt, 0) + 1
        if lt == "internal":
            return f'<a href="{resolved}">{text}</a>'
        if lt == "external":
            return f'<a href="{resolved}" class="external-link">{text} ↗</a>'
        return m.group(0)

    processed = re.sub(r'<a\s+href="([^"]+)">(.*?)</a>', replace_link, html)
    return processed, stats

"""Shared Markdown utilities for EPUB building."""

import re

import markdown


def md_to_html(md_text: str) -> str:
    """Convert Markdown to HTML with standard extensions."""
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "toc", "smarty", "sane_lists"],
    )


def parse_md_header(md_text: str) -> dict:
    """Extract metadata header from intermediate Markdown.

    Expected format:
        # Title
        > source_url
        > fetch_date
        > language
    """
    meta: dict[str, str] = {"title": "", "source_url": "", "fetch_date": "", "language": ""}
    m = re.search(r"^# (.+)$", md_text, re.MULTILINE)
    if m:
        meta["title"] = m.group(1)
    m = re.search(r"来源: (.+?)\s*$", md_text, re.MULTILINE)
    if m:
        meta["source_url"] = m.group(1).strip()
    m = re.search(r"抓取日期: (.+?)\s*$", md_text, re.MULTILINE)
    if m:
        meta["fetch_date"] = m.group(1).strip()
    m = re.search(r"语言: (.+?)\s*$", md_text, re.MULTILINE)
    if m:
        meta["language"] = m.group(1).strip()
    return meta


def strip_md_header(md_text: str) -> str:
    """Remove metadata header lines (# title, > meta) from Markdown."""
    lines = md_text.split("\n")
    result: list[str] = []
    in_header = True
    blank_count = 0
    for line in lines:
        if in_header:
            if line.startswith("# ") or line.startswith("> "):
                continue
            elif line.strip() == "":
                blank_count += 1
                if blank_count >= 2:
                    in_header = False
                continue
            else:
                in_header = False
                result.append(line)
        else:
            result.append(line)
    return "\n".join(result)


def ensure_h2_ids(html: str) -> str:
    """Add id attributes to <h2> tags that lack them."""
    counter = 0

    def add_id(m: re.Match) -> str:
        nonlocal counter
        tag = m.group(0)
        if "id=" in tag:
            return tag
        counter += 1
        slug = re.sub(
            r"[^\w一-鿿]+",
            "-",
            re.sub(r"<[^>]+>", "", m.group(1)).strip(),
        ).strip("-").lower()
        if not slug:
            slug = f"h2-{counter}"
        return f'<h2 id="{slug}">{m.group(1)}</h2>'

    return re.sub(r"<h2>(.*?)</h2>", add_id, html, flags=re.DOTALL)


def strip_yaml_frontmatter(md_text: str) -> tuple[dict[str, str], str]:
    """Strip YAML frontmatter from Docusaurus Markdown.

    Returns (frontmatter_dict, body_text).
    """
    meta: dict[str, str] = {}
    if not md_text.startswith("---"):
        return meta, md_text

    end = md_text.find("---", 3)
    if end == -1:
        return meta, md_text

    yaml_block = md_text[3:end].strip()
    for line in yaml_block.split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            meta[key.strip()] = val.strip().strip('"').strip("'")

    body = md_text[end + 3 :].lstrip("\n")
    return meta, body


def convert_docusaurus_admonitions(md_text: str) -> str:
    """Convert Docusaurus :::tip/info/warning admonitions to blockquotes."""
    def replace_admonition(m: re.Match) -> str:
        admonition_type = m.group(1)
        content = m.group(2).strip()
        prefix_map = {
            "tip": "Tip",
            "info": "Info",
            "warning": "Warning",
            "danger": "Danger",
            "note": "Note",
            "caution": "Caution",
        }
        prefix = prefix_map.get(admonition_type, admonition_type.title())
        lines = content.split("\n")
        quoted = "\n".join(f"> {line}" for line in lines)
        return f"> **{prefix}:**\n>\n{quoted}"

    # Match :::type\n...\n:::
    pattern = r":::(tip|info|warning|danger|note|caution)\s*\n(.*?)\n:::"
    return re.sub(pattern, replace_admonition, md_text, flags=re.DOTALL)

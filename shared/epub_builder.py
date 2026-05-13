"""Shared EPUB building engine — config-agnostic."""

import re
import uuid
from pathlib import Path
from typing import Any

from ebooklib import epub

from .link_utils import classify_link, process_links_in_md
from .markdown_utils import ensure_h2_ids, md_to_html, parse_md_header, strip_md_header
from .diagram_utils import convert_diagrams_in_html


def extract_h2_toc(html: str, chapter_file: str) -> list[epub.Link]:
    """Extract <h2> entries as EPUB TOC links."""
    entries: list[epub.Link] = []
    for m in re.finditer(
        r'<h2[^>]*id="([^"]*)"[^>]*>(.*?)</h2>', html, re.DOTALL
    ):
        h2_title = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        if h2_title:
            entries.append(
                epub.Link(
                    href=f"{chapter_file}#{m.group(1)}",
                    title=h2_title,
                    uid=f"h2-{m.group(1)}",
                )
            )
    return entries


def download_images_for_md(
    md_text: str, slug: str, assets_dir: str
) -> tuple[str, dict[str, int]]:
    """Download images referenced in Markdown. Returns (updated_md, stats)."""
    stats: dict[str, int] = {"success": 0, "failed": 0}
    assets = Path(assets_dir)
    assets.mkdir(parents=True, exist_ok=True)
    # Relative link prefix for markdown (avoids leaking absolute filesystem paths)
    link_prefix = f"../{assets.parent.name}/{assets.name}"

    import requests as req

    def try_download(m: re.Match) -> str:
        alt_text = m.group(1)
        url = m.group(2)
        if url.startswith("data:") or url.startswith("/"):
            stats["failed"] += 1
            return m.group(0)
        try:
            ext = Path(url.split("?")[0]).suffix or ".png"
            fname = f"{slug}-{stats['success'] + stats['failed']}{ext}"
            local = assets / fname
            if not local.exists():
                r = req.get(url, timeout=15, headers={"User-Agent": "agent-docs-lab/0.1"})
                if r.status_code == 200 and len(r.content) > 100:
                    local.write_bytes(r.content)
                else:
                    stats["failed"] += 1
                    return m.group(0)
            stats["success"] += 1
            return f"![{alt_text}]({link_prefix}/{fname})"
        except Exception:
            stats["failed"] += 1
            return m.group(0)

    processed = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", try_download, md_text)
    return processed, stats


def _embed_images(
    book: epub.EpubBook,
    chapters: list[epub.EpubHtml],
    output_dir: str,
    assets_dir: str,
) -> int:
    """Scan chapter HTML for <img> references and embed files into EPUB."""
    import mimetypes

    img_pattern = re.compile(r'<img[^>]+src="([^"]+)"')
    referenced: set[str] = set()
    for ch in chapters:
        for m in img_pattern.finditer(ch.content):
            src = m.group(1)
            if not src.startswith(("http://", "https://", "data:")):
                referenced.add(src)

    embedded = 0
    out_parent = Path(output_dir).parent
    for img_ref in sorted(referenced):
        local_path = out_parent / img_ref.lstrip("./")
        if not local_path.exists():
            continue
        mime = mimetypes.guess_type(str(local_path))[0] or "application/octet-stream"
        ep_name = img_ref.lstrip("./")
        img_item = epub.EpubImage()
        img_item.file_name = ep_name
        img_item.media_type = mime
        img_item.content = local_path.read_bytes()
        book.add_item(img_item)
        embedded += 1

    if embedded:
        print(f"  [IMG] Embedded {embedded} images")
    return embedded


def _build_nested_toc(
    sections: list[dict[str, Any]],
    chapter_map: dict[str, tuple],
    flat_toc: list,
) -> list:
    """Build nested TOC from sidebar section definitions.

    Each section: {"label": str, "slugs": [str], "children": [...]}.
    slugs without a section go in as flat entries.
    """
    toc: list = []
    for sec in sections:
        if "label" in sec and ("slugs" in sec or "children" in sec):
            children: list = []
            for slug in sec.get("slugs", []):
                if slug in chapter_map:
                    ch, h2s = chapter_map[slug]
                    children.append((ch, h2s) if h2s else ch)
            if "children" in sec:
                children.extend(_build_nested_toc(sec["children"], chapter_map, flat_toc))
            if children:
                section = epub.Section(sec["label"])
                toc.append((section, children))
        elif "slug" in sec:
            slug = sec["slug"]
            if slug in chapter_map:
                ch, h2s = chapter_map[slug]
                toc.append((ch, h2s) if h2s else ch)
    return toc


def build_volume(
    vol_id: str,
    *,
    # Config values (passed from agent-specific caller)
    volumes: dict[str, dict[str, Any]],
    all_slugs: list[str],
    title_map: dict[str, str],
    fallback_en_slugs: set[str],
    markdown_dir: str,
    styles_dir: str,
    output_dir: str,
    assets_dir: str,
    css_filename: str = "epub.css",
    docs_base: str = "",
    url_pattern: str = r"^/docs/(?:zh-CN|en)/([^#/\s]+)(.*)",
    book_title_template: str = "{vol_name}",
    book_language: str = "en",
    book_author: str = "Unknown",
    source_label: str = "Source",
    fallback_notice_html: str = "",
    # Official sidebar ordering
    ordered_slugs: list[str] | None = None,
    toc_sections: list[dict[str, Any]] | None = None,
) -> dict:
    """Build one EPUB volume.

    All config is passed as keyword arguments — no global config import.
    Returns a stats dict.
    """
    vol = volumes[vol_id]
    vol_name = vol["name"]
    vol_file = vol["file"]

    # Resolve slugs for this volume
    slugs_spec = vol["slugs"]
    if slugs_spec is None:
        epub_slugs = set(all_slugs)
    elif isinstance(slugs_spec, str):
        epub_slugs = {s for s in all_slugs if s.startswith(slugs_spec)}
    else:
        epub_slugs = set(slugs_spec)

    print(f"\n{'=' * 60}")
    print(f"  Building: {vol_id} — {vol_name} ({len(epub_slugs)} pages)")
    print(f"{'=' * 60}\n")

    md_dir = Path(markdown_dir)
    css_path = Path(styles_dir) / css_filename
    output_path = Path(output_dir) / vol_file

    if not css_path.exists():
        return {"vol_id": vol_id, "vol_name": vol_name, "error": "CSS not found", "chapters": 0}

    css_content = css_path.read_text(encoding="utf-8")

    book = epub.EpubBook()
    book.set_identifier(str(uuid.uuid4()))
    book.set_title(book_title_template.format(vol_name=vol_name, vol_id=vol_id))
    book.set_language(book_language)
    book.add_author(book_author)

    style = epub.EpubItem(
        uid="style",
        file_name="style/default.css",
        media_type="text/css",
        content=css_content,
    )
    book.add_item(style)

    chapters: list[epub.EpubHtml] = []
    toc_tree: list = []
    chapter_map: dict[str, tuple] = {}  # slug -> (chapter, h2_entries)
    chapter_stats: list[dict] = []
    total_int = total_ext = total_img_ok = total_img_fail = 0

    if ordered_slugs is not None:
        seen_slugs: set[str] = set()
        sorted_slugs = []
        for s in ordered_slugs:
            if s in epub_slugs and s not in seen_slugs:
                seen_slugs.add(s)
                sorted_slugs.append(s)
    else:
        sorted_slugs = sorted(
            epub_slugs,
            key=lambda s: all_slugs.index(s) if s in all_slugs else 999,
        )

    for slug in sorted_slugs:
        md_file = md_dir / f"{slug.replace('/', '-')}.md"
        if not md_file.exists():
            chapter_stats.append({"slug": slug, "title": slug, "status": "missing"})
            continue

        try:
            md_text = md_file.read_text(encoding="utf-8")
            meta = parse_md_header(md_text)
            body_md = strip_md_header(md_text)

            # Download images
            body_md, img_stats = download_images_for_md(
                body_md, slug.replace("/", "-"), assets_dir
            )
            total_img_ok += img_stats["success"]
            total_img_fail += img_stats["failed"]

            # Process links
            processed_md, link_stats = process_links_in_md(
                body_md, epub_slugs, docs_base, url_pattern
            )
            body_html = md_to_html(processed_md)
            body_html, diag_stats = convert_diagrams_in_html(body_html, slug)
            body_html = ensure_h2_ids(body_html)

            title = meta.get("title") or title_map.get(slug, slug)
            source_line = (
                f'<p class="source-attr">{source_label}: '
                f'{meta.get("source_url", "")} | '
                f'{meta.get("fetch_date", "")} | '
                f'{meta.get("language", "")}</p>'
            )

            fallback_note = ""
            if slug in fallback_en_slugs and fallback_notice_html:
                fallback_note = fallback_notice_html

            chapter_file = f"{slug.replace('/', '-')}.xhtml"

            # Fix image paths for EPUB: chapters are in EPUB/, images in EPUB/assets/
            body_html_fixed = body_html.replace('src="../assets/', 'src="assets/')

            chapter = epub.EpubHtml(
                title=title, file_name=chapter_file, lang=book_language
            )
            chapter.content = (
                f"<html><body><h1>{title}</h1>"
                f"{source_line}{fallback_note}{body_html_fixed}</body></html>"
            )
            chapter.add_item(style)

            book.add_item(chapter)
            chapters.append(chapter)

            h2_entries = extract_h2_toc(chapter.content, chapter_file)
            toc_tree.append((chapter, h2_entries) if h2_entries else chapter)
            chapter_map[slug] = (chapter, h2_entries)

            total_int += link_stats["internal"]
            total_ext += link_stats["external"]
            chapter_stats.append(
                {
                    "slug": slug,
                    "title": title,
                    "chars": len(body_md),
                    "internal": link_stats["internal"],
                    "external": link_stats["external"],
                    "images_ok": img_stats["success"],
                    "images_fail": img_stats["failed"],
                    "status": "ok",
                }
            )
            print(f"  [OK] {title} ({len(body_md):,} chars)")

        except Exception as e:
            chapter_stats.append(
                {"slug": slug, "title": slug, "status": "error", "error": str(e)}
            )
            print(f"  [ERR] {slug}: {e}")

    if not chapters:
        print(f"  [WARN] No chapters for {vol_name}")
        return {"vol_id": vol_id, "vol_name": vol_name, "chapters": 0, "error": "no chapters"}

    if toc_sections is not None:
        book.toc = _build_nested_toc(toc_sections, chapter_map, toc_tree)
    else:
        book.toc = toc_tree
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = ["nav"] + chapters

    # Embed referenced images into EPUB package
    img_embed_count = _embed_images(book, chapters, output_dir, assets_dir)

    try:
        epub.write_epub(str(output_path), book)
        size_kb = output_path.stat().st_size / 1024
    except Exception as e:
        return {
            "vol_id": vol_id,
            "vol_name": vol_name,
            "chapters": len(chapters),
            "error": str(e),
        }

    result = {
        "vol_id": vol_id,
        "vol_name": vol_name,
        "file": vol_file,
        "chapters": len(chapters),
        "size_kb": size_kb,
        "internal_links": total_int,
        "external_links": total_ext,
        "images_ok": total_img_ok,
        "images_fail": total_img_fail,
        "images_embedded": img_embed_count,
        "chapter_stats": chapter_stats,
    }
    print(f"\n  [EPUB] {vol_file} ({size_kb:.1f} KB, {len(chapters)} chapters)")
    return result

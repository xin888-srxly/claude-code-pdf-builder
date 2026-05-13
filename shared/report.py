"""Shared build report generation."""

from datetime import datetime, timezone
from pathlib import Path


def write_final_report(
    vol_results: list[dict],
    fetch_reports: list[dict],
    report_path: str,
    project_title: str = "Agent Docs Build Report",
) -> None:
    """Write a Markdown build report with per-volume and per-page stats."""
    date = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        f"# Build Report — {project_title}\n",
        f"**Date:** {date}\n",
    ]

    zh_ok = sum(1 for r in fetch_reports if r.get("status") == "success_zh")
    en_fb = sum(1 for r in fetch_reports if r.get("status") == "fallback_en")
    failed = sum(1 for r in fetch_reports if r.get("status") == "failed")

    lines.append("## Overview\n")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Total pages | {len(fetch_reports)} |")
    lines.append(f"| Chinese success | {zh_ok} |")
    lines.append(f"| Fallback English | {en_fb} |")
    lines.append(f"| Fetch failed | {failed} |")

    total_ch = sum(v.get("chapters", 0) for v in vol_results)
    total_int = sum(v.get("internal_links", 0) for v in vol_results)
    total_ext = sum(v.get("external_links", 0) for v in vol_results)
    total_img_ok = sum(v.get("images_ok", 0) for v in vol_results)
    total_img_fail = sum(v.get("images_fail", 0) for v in vol_results)

    lines.append(f"| Total chapters output | {total_ch} |")
    lines.append(f"| Total internal links | {total_int} |")
    lines.append(f"| Total external links | {total_ext} |")
    lines.append(f"| Images OK | {total_img_ok} |")
    lines.append(f"| Images failed | {total_img_fail} |")

    lines.append("\n## Volume Summary\n")
    lines.append("| Vol | Name | Chapters | Size | Internal | External |")
    lines.append("|-----|------|----------|------|----------|----------|")
    for v in vol_results:
        err = v.get("error", "")
        size = f"{v.get('size_kb', 0):.1f} KB" if "size_kb" in v else err
        lines.append(
            f"| {v['vol_id']} | {v['vol_name']} | "
            f"{v.get('chapters', 0)} | {size} | "
            f"{v.get('internal_links', 0)} | {v.get('external_links', 0)} |"
        )

    lines.append("\n## Per-Page Details\n")
    lines.append(
        "| slug | volume | chars | internal | external | img OK | img fail |"
    )
    lines.append(
        "|------|--------|-------|----------|----------|--------|----------|"
    )
    for v in vol_results:
        for cs in v.get("chapter_stats", []):
            if cs.get("status") != "ok":
                continue
            lines.append(
                f"| {cs['slug']} | {v['vol_id']} | "
                f"{cs.get('chars', 0):,} | {cs.get('internal', 0)} | "
                f"{cs.get('external', 0)} | {cs.get('images_ok', 0)} | "
                f"{cs.get('images_fail', 0)} |"
            )

    skipped = [
        cs
        for v in vol_results
        for cs in v.get("chapter_stats", [])
        if cs.get("status") != "ok"
    ]
    if skipped:
        lines.append("\n## Skipped/Failed Pages\n")
        for cs in skipped:
            reason = cs.get("error", cs.get("status", "unknown"))
            lines.append(f"- `{cs['slug']}` — {reason}")

    fb = [r for r in fetch_reports if r.get("status") == "fallback_en"]
    if fb:
        lines.append("\n## Fallback English Pages\n")
        for r in fb:
            lines.append(
                f"- **{r.get('title', r['slug'])}** — "
                f"`{r['slug']}` — {r.get('url_used', '')}"
            )

    Path(report_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"\n  [report] {report_path}")

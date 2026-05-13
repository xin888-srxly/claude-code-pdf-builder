#!/usr/bin/env python3
"""
make_inventory.py — Parse llms.txt and generate docs-inventory.md.

Usage:
    cd claude-code-pdf-builder
    python make_inventory.py
"""

import re
import requests
import config

LLMS_TXT_URL = config.LLMS_TXT_URL

# ---- Volume definitions ----
# Each volume: id, name, output filename, slug list

V01_SLUGS = {
    "overview", "quickstart", "setup", "authentication",
    "common-workflows", "best-practices",
    "cli-reference", "commands", "interactive-mode",
    "memory", "claude-directory", "settings", "env-vars",
    "permission-modes", "permissions", "auto-mode-config",
    "context-window", "checkpointing",
    "troubleshooting", "errors",
    "features-overview", "skills", "hooks-guide", "hooks",
    "sub-agents", "mcp", "output-styles",
}

V02_SLUGS = {
    "sandboxing", "security", "data-usage", "costs",
    "monitoring-usage", "debug-your-config",
    "how-claude-code-works", "glossary", "tools-reference",
    "plugins", "plugins-reference", "plugin-dependencies",
    "plugin-marketplaces", "discover-plugins",
    "code-review",
    "terminal-config", "keybindings",
    "fast-mode", "fullscreen", "voice-dictation", "statusline",
    "model-config", "computer-use", "devcontainer",
    "troubleshoot-install",
}

V03_SLUGS = {
    "github-actions", "gitlab-ci-cd", "github-enterprise-server",
    "slack", "chrome",
    "channels", "channels-reference",
    "remote-control", "deep-links",
    "scheduled-tasks", "routines", "headless",
    "claude-code-on-the-web", "web-quickstart",
    "desktop", "desktop-quickstart", "desktop-scheduled-tasks",
    "vs-code", "jetbrains",
    "ultraplan", "ultrareview",
    "platforms", "agent-teams",
}

V04_SLUGS = {
    "admin-setup", "analytics",
    "amazon-bedrock", "google-vertex-ai", "microsoft-foundry",
    "network-config", "llm-gateway",
    "server-managed-settings",
    "third-party-integrations",
    "legal-and-compliance", "zero-data-retention",
    "champion-kit", "communications-kit",
}

# Volume 05: all agent-sdk/* slugs (matched by prefix)
V05_PREFIX = "agent-sdk/"

# Volume 06: changelog + whats-new/*
V06_SLUGS = {
    "changelog", "whats-new/index",
    "whats-new/2026-w13", "whats-new/2026-w14", "whats-new/2026-w15",
    "whats-new/2026-w16", "whats-new/2026-w17", "whats-new/2026-w18",
    "whats-new/2026-w19",
}

VOLUMES = [
    {"id": "01", "name": "核心学习", "file": "01-claude-code-core-learning.zh-CN.epub", "slugs": V01_SLUGS},
    {"id": "02", "name": "受控工作流", "file": "02-claude-code-controlled-workflow.zh-CN.epub", "slugs": V02_SLUGS},
    {"id": "03", "name": "自动化与集成", "file": "03-claude-code-automation-integrations.zh-CN.epub", "slugs": V03_SLUGS},
    {"id": "04", "name": "企业平台", "file": "04-claude-code-enterprise-platform.zh-CN.epub", "slugs": V04_SLUGS},
    {"id": "06", "name": "最新动态", "file": "06-claude-code-whats-new.zh-CN.epub", "slugs": V06_SLUGS},
]


def classify_slug(slug: str) -> str:
    """Return volume ID for a slug."""
    for vol in VOLUMES:
        if slug in vol["slugs"]:
            return vol["id"]
    if slug.startswith(V05_PREFIX):
        return "05"
    return "??"


def parse_llms_txt(text: str) -> list[dict]:
    """Parse llms.txt into list of {slug, title, url, description}."""
    entries = []
    for m in re.finditer(r'- \[(.+?)\]\(https://code\.claude\.com/docs/en/(.+?)\.md\): (.+)', text):
        title = m.group(1)
        slug = m.group(2)
        url = f"https://code.claude.com/docs/en/{slug}"
        desc = m.group(3).strip()
        entries.append({
            "slug": slug,
            "title": title,
            "url_en": url,
            "url_zh": f"https://code.claude.com/docs/zh-CN/{slug}",
            "desc": desc,
        })
    return entries


def main():
    print("Fetching llms.txt...")
    resp = requests.get(LLMS_TXT_URL, timeout=30)
    resp.raise_for_status()
    text = resp.text

    entries = parse_llms_txt(text)
    print(f"Parsed {len(entries)} pages from llms.txt\n")

    # Classify each entry
    for e in entries:
        vol_id = classify_slug(e["slug"])
        e["volume"] = vol_id

    # Check for unclassified
    unclassified = [e for e in entries if e["volume"] == "??"]
    if unclassified:
        print(f"WARNING: {len(unclassified)} unclassified pages:")
        for e in unclassified:
            print(f"  {e['slug']}")
        print()

    # Generate inventory markdown
    lines = [
        "# Docs Inventory — Claude Code 中文文档全量归档\n",
        f"来源: {LLMS_TXT_URL}\n",
        f"总页面数: {len(entries)}\n",
        "## 分册概览\n",
        "| 分册 | 名称 | 页面数 | 输出文件 |",
        "|------|------|--------|----------|",
    ]

    # Volume 00 all-in-one
    lines.append(f"| 00 | 全量归档 | {len(entries)} | 00-claude-code-all-in-one.zh-CN.epub |")

    # Count per volume
    vol_counts = {}
    for e in entries:
        vid = e["volume"]
        vol_counts[vid] = vol_counts.get(vid, 0) + 1

    vol_names = {
        "01": "核心学习",
        "02": "受控工作流",
        "03": "自动化与集成",
        "04": "企业平台",
        "05": "Agent SDK",
        "06": "最新动态",
    }
    vol_files = {
        "01": "01-claude-code-core-learning.zh-CN.epub",
        "02": "02-claude-code-controlled-workflow.zh-CN.epub",
        "03": "03-claude-code-automation-integrations.zh-CN.epub",
        "04": "04-claude-code-enterprise-platform.zh-CN.epub",
        "05": "05-claude-code-agent-sdk.zh-CN.epub",
        "06": "06-claude-code-whats-new.zh-CN.epub",
    }

    for vid in ["01", "02", "03", "04", "05", "06"]:
        name = vol_names.get(vid, "?")
        count = vol_counts.get(vid, 0)
        fname = vol_files.get(vid, "?")
        lines.append(f"| {vid} | {name} | {count} | {fname} |")

    if "??" in vol_counts:
        lines.append(f"| ?? | 未分类 | {vol_counts['??']} | — |")

    # Detailed listing per volume
    for vid in ["00", "01", "02", "03", "04", "05", "06", "??"]:
        if vid == "00":
            vol_entries = entries
            lines.append(f"\n## 00 — 全量归档 ({len(entries)} 页)\n")
        else:
            vol_entries = [e for e in entries if e["volume"] == vid]
            if not vol_entries:
                continue
            name = vol_names.get(vid, "未分类")
            lines.append(f"\n## {vid} — {name} ({len(vol_entries)} 页)\n")

        lines.append("| # | slug | 标题 | 中文 URL | 英文 URL |")
        lines.append("|---|------|------|----------|----------|")
        for i, e in enumerate(vol_entries, 1):
            slug_md = f"`{e['slug']}`"
            zh_url = f"[zh-CN]({e['url_zh']})"
            en_url = f"[en]({e['url_en']})"
            lines.append(f"| {i} | {slug_md} | {e['title']} | {zh_url} | {en_url} |")

    output_path = "docs-inventory.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Written {output_path} ({len(entries)} pages, {len(unclassified)} unclassified)")
    print(f"\nVolume summary:")
    for vid in ["01", "02", "03", "04", "05", "06"]:
        print(f"  {vid} {vol_names.get(vid, '?')}: {vol_counts.get(vid, 0)} pages")
    if unclassified:
        print(f"  ?? 未分类: {len(unclassified)} pages")


if __name__ == "__main__":
    main()

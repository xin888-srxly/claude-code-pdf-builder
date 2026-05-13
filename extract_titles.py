#!/usr/bin/env python3
"""Extract page titles from cached HTML files."""
import re
import sys
sys.path.insert(0, ".")
import config
from pathlib import Path

results = {}
for slug in config.ALL_SLUGS:
    safe = slug.replace("/", "-")
    for prefix in ["zh", "en"]:
        cache_file = Path(f"cache/raw-html/{prefix}-{safe}.html")
        if not cache_file.exists():
            continue
        # Read in chunks to find <title> early
        title = ""
        with open(cache_file, "r", encoding="utf-8") as f:
            chunk = f.read(50000)
        m = re.search(r"<title[^>]*>(.*?)</title>", chunk, re.DOTALL)
        if m:
            title = m.group(1).strip()
            title = re.sub(r"\s*[–—-]\s*Claude Code.*$", "", title).strip()
        if not title:
            title = slug
        results[slug] = title
        break

# Output as Python dict
lines = ["TITLE_MAP = {"]
for slug in sorted(results.keys()):
    t = results[slug].replace('"', '\\"')
    lines.append(f'    "{slug}": "{t}",')
lines.append("}")
print("\n".join(lines))

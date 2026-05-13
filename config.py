"""Configuration — thin loader over config.yaml."""

from pathlib import Path

import yaml

_CONFIG_PATH = Path(__file__).parent / "config.yaml"
_cfg = yaml.safe_load(_CONFIG_PATH.read_text(encoding="utf-8"))

# ---- URLs ----
BASE_URL_ZH = _cfg["urls"]["base_url_zh"]
BASE_URL_EN = _cfg["urls"]["base_url_en"]
LLMS_TXT_URL = _cfg["urls"]["llms_txt_url"]

# ---- Paths ----
CACHE_DIR = _cfg["paths"]["cache_dir"]
MARKDOWN_DIR = _cfg["paths"]["markdown_dir"]
OUTPUT_DIR = _cfg["paths"]["output_dir"]
STYLES_DIR = _cfg["paths"]["styles_dir"]
ASSETS_DIR = _cfg["paths"]["assets_dir"]
BUILD_REPORT = _cfg["paths"]["build_report"]

# ---- Title map & fallback slugs ----
TITLE_MAP = _cfg["title_map"]
FALLBACK_EN_SLUGS = set(_cfg.get("fallback_en_slugs", []))

# ---- Volumes ----
VOLUMES = {}
for _vid, _vol in _cfg["volumes"].items():
    _slugs = _vol["slugs"]
    if isinstance(_slugs, list):
        _slugs = set(_slugs)
    VOLUMES[_vid] = {"name": _vol["name"], "file": _vol["file"], "slugs": _slugs}

# ---- All slugs (union of all volume slug lists) ----
_all: set[str] = set()
for _vol in VOLUMES.values():
    if isinstance(_vol["slugs"], set):
        _all |= _vol["slugs"]
ALL_SLUGS = sorted(_all)

# ---- Legacy aliases (used by build_epub.py / build_pdf.py) ----
MVP_PAGES = [{"slug": s, "title": s, "order": i} for i, s in enumerate(sorted(VOLUMES["01"]["slugs"]))]
PAGES = MVP_PAGES

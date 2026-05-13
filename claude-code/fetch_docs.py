#!/usr/bin/env python3
"""
claude-code/fetch_docs.py — Fetch Claude Code docs via ClaudeDocsSource.

Usage:
    cd claude-code
    python fetch_docs.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sources.claude_code_docs import ClaudeDocsSource


def main():
    source = ClaudeDocsSource()
    source.fetch()


if __name__ == "__main__":
    main()

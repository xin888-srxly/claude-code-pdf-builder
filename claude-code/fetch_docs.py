#!/usr/bin/env python3
"""
claude-code/fetch_docs.py — Wrapper that runs the root-level fetch_docs.py.

The actual Claude Code fetching logic is in the root fetch_docs.py
which imports from the root config.py.
"""

import subprocess
import sys
from pathlib import Path

root_fetch = Path(__file__).parent.parent / "fetch_docs.py"
subprocess.run([sys.executable, str(root_fetch)], check=True)

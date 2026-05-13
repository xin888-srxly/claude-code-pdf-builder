#!/usr/bin/env python3
"""
build_all.py — Build all agent documentation EPUBs.

Runs fetch + build for each agent in the project.

Usage:
    python build_all.py                  # build all agents
    python build_all.py claude-code      # build only Claude Code
    python build_all.py hermes-agent     # build only Hermes Agent
"""

import os
import subprocess
import sys
from pathlib import Path

AGENTS = ["claude-code", "hermes-agent"]


def build_agent(agent_dir: str) -> bool:
    """Run fetch + build for an agent directory."""
    agent_path = Path(__file__).parent / agent_dir
    if not agent_path.is_dir():
        print(f"  [SKIP] {agent_dir}/ not found")
        return False

    fetch_script = agent_path / "fetch_docs.py"
    build_script = agent_path / "build_all.py"

    if not fetch_script.exists() or not build_script.exists():
        print(f"  [SKIP] {agent_dir}/ missing scripts")
        return False

    print(f"\n{'=' * 60}")
    print(f"  {agent_dir} — Fetch")
    print(f"{'=' * 60}")
    result = subprocess.run(
        [sys.executable, str(fetch_script)],
        cwd=str(agent_path),
        check=False,
    )
    if result.returncode != 0:
        print(f"  [ERR] {agent_dir} fetch failed (exit {result.returncode})")
        return False

    print(f"\n{'=' * 60}")
    print(f"  {agent_dir} — Build EPUBs")
    print(f"{'=' * 60}")
    result = subprocess.run(
        [sys.executable, str(build_script)],
        cwd=str(agent_path),
        check=False,
    )
    if result.returncode != 0:
        print(f"  [ERR] {agent_dir} build failed (exit {result.returncode})")
        return False

    print(f"  [OK] {agent_dir} complete")
    return True


def main():
    agents = sys.argv[1:] if len(sys.argv) > 1 else AGENTS

    print("=== Agent Docs Lab — Build All ===\n")
    print(f"Agents: {', '.join(agents)}\n")

    results: dict[str, bool] = {}
    for agent in agents:
        results[agent] = build_agent(agent)

    print(f"\n{'=' * 60}")
    print("  Summary")
    print(f"{'=' * 60}")
    for agent, ok in results.items():
        status = "OK" if ok else "FAILED"
        print(f"  [{status}] {agent}")

    if all(results.values()):
        print("\n  All agents built successfully.")
    else:
        print("\n  Some agents failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()

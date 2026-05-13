"""HTML template builders for flow diagrams, lifecycle timelines, and dependency graphs.

Provides structured HTML generators for common diagram types found in the
Developer Guide, plus a main entry function that content-matches specific
diagrams in known chapters.
"""

from __future__ import annotations

import html as html_module
import re
from typing import Any

from .diagram_utils import _convert_architecture
from .diagram_utils import _convert_gateway
from .diagram_utils import _has_box_chars

# ---------------------------------------------------------------------------
# Directory-tree detection
# ---------------------------------------------------------------------------

_TREE_RE = re.compile(r"[├└]──")


def _is_directory_tree(text: str) -> bool:
    """Return True if the code block is a directory tree listing."""
    return bool(_TREE_RE.search(text))


# ---------------------------------------------------------------------------
# Template: flow diagram
# ---------------------------------------------------------------------------


def flow_diagram(
    steps: list[str | list[str]],
    title: str = "",
) -> str:
    """Build a vertical flow diagram with arrows between steps.

    Each step is a ``div.diagram-flow-step``.  When a list element is itself
    a list it represents parallel branches rendered inside a
    ``div.diagram-flow-branch``.
    """
    parts: list[str] = ['<div class="diagram-flow">']

    if title:
        parts.append(
            f'<div class="diagram-flow-title">{html_module.escape(title)}</div>'
        )

    first_step = True
    for step in steps:
        if not first_step:
            parts.append('<div class="diagram-flow-arrow">&#9660;</div>')
        first_step = False

        if isinstance(step, list):
            # Parallel branches
            parts.append('<div class="diagram-flow-branch">')
            for branch_step in step:
                parts.append(
                    '<div class="diagram-flow-branch-step">'
                    f"{_render_step_text(branch_step)}"
                    "</div>"
                )
            parts.append("</div>")
        else:
            parts.append(
                f'<div class="diagram-flow-step">{_render_step_text(step)}</div>'
            )

    parts.append("</div>")
    return "\n".join(parts)


def _render_step_text(text: str) -> str:
    """Wrap backtick-quoted fragments in <code> tags, escape the rest."""
    # Split on backtick-delimited code spans, escape non-code parts.
    segments = re.split(r"`([^`]+)`", text)
    rendered: list[str] = []
    for idx, segment in enumerate(segments):
        if idx % 2 == 0:
            rendered.append(html_module.escape(segment))
        else:
            rendered.append(f"<code>{html_module.escape(segment)}</code>")
    return "".join(rendered)


# ---------------------------------------------------------------------------
# Template: lifecycle timeline
# ---------------------------------------------------------------------------


def lifecycle_timeline(stages: list[dict[str, Any]], title: str = "") -> str:
    """Build a numbered vertical lifecycle timeline.

    Each stage dict: ``{"num": 1, "label": "Step", "desc": "optional"}``.
    """
    parts: list[str] = ['<div class="diagram-lifecycle">']

    if title:
        parts.append(
            f'<div class="diagram-lifecycle-title">{html_module.escape(title)}</div>'
        )

    for stage in stages:
        num = stage.get("num", "")
        label = html_module.escape(str(stage.get("label", "")))
        desc = stage.get("desc")
        parts.append('<div class="diagram-lifecycle-stage">')
        parts.append(
            f'<div class="diagram-lifecycle-num">{html_module.escape(str(num))}</div>'
        )
        parts.append(f'<div class="diagram-lifecycle-label">{label}</div>')
        if desc:
            parts.append(
                f'<div class="diagram-lifecycle-desc">'
                f"{html_module.escape(str(desc))}</div>"
            )
        parts.append("</div>")

    parts.append("</div>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Template: dependency graph
# ---------------------------------------------------------------------------


def dependency_graph(layers: list[dict[str, Any]], title: str = "") -> str:
    """Build a bottom-up dependency graph using diagram-flow container class.

    Each layer: ``{"label": "Name", "nodes": ["a", "b"]}``.
    Layers are rendered bottom-up with upward arrows between them.
    """
    parts: list[str] = ['<div class="diagram-flow">']

    if title:
        parts.append(
            f'<div class="diagram-flow-title">{html_module.escape(title)}</div>'
        )

    # Render layers in reverse order (bottom-up display)
    first_layer = True
    for layer in reversed(layers):
        if not first_layer:
            parts.append('<div class="diagram-flow-arrow">&#9650;</div>')
        first_layer = False

        label = html_module.escape(str(layer.get("label", "")))
        nodes = layer.get("nodes", [])

        parts.append('<div class="diagram-flow-layer">')
        parts.append(f'<div class="diagram-flow-layer-label">{label}</div>')
        parts.append('<div class="diagram-flow-nodes">')
        for node in nodes:
            parts.append(
                f'<div class="diagram-flow-node">'
                f"{_render_step_text(str(node))}</div>"
            )
        parts.append("</div>")
        parts.append("</div>")

    parts.append("</div>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Slug-specific converters
# ---------------------------------------------------------------------------


def _convert_arch_cli_flow(content: str) -> str | None:
    """CLI Session Flow diagram for developer-guide/architecture."""
    if "HermesCLI.process_input" not in content:
        return None
    return flow_diagram(
        [
            "User input",
            "`HermesCLI.process_input()`",
            "`AIAgent.run_conversation()`",
            "`prompt_builder.build_system_prompt()`",
            "`runtime_provider.resolve_runtime_provider()`",
            "API call (chat_completions / codex_responses / anthropic_messages)",
            "tool_calls? → `model_tools.handle_function_call()` → loop",
            "final response → display → save to SessionDB",
        ],
        title="CLI Session Flow",
    )


def _convert_arch_gateway_flow(content: str) -> str | None:
    """Gateway Message Flow diagram for developer-guide/architecture."""
    if "Adapter.on_message" not in content:
        return None
    return flow_diagram(
        [
            "Platform event → `Adapter.on_message()` → MessageEvent",
            "`GatewayRunner._handle_message()`",
            "authorize user → resolve session key",
            "create AIAgent with session history",
            "`AIAgent.run_conversation()`",
            "deliver response back through adapter",
        ],
        title="Gateway Message Flow",
    )


def _convert_arch_cron_flow(content: str) -> str | None:
    """Cron Job Execution Flow diagram for developer-guide/architecture."""
    if "Scheduler tick" not in content and "load due jobs" not in content:
        return None
    return flow_diagram(
        [
            "Scheduler tick → load due jobs",
            "resolve session & adapter for each job",
            "instantiate AIAgent with session history",
            "`AIAgent.run_conversation()`",
            "deliver response via adapter",
            "mark job complete / reschedule",
        ],
        title="Cron Job Execution Flow",
    )


def _convert_arch_dependency_graph(content: str) -> str | None:
    """File Dependency Chain for developer-guide/architecture."""
    if "tools/registry.py" not in content or "↑" not in content:
        return None
    return dependency_graph(
        [
            {
                "label": "No Dependencies",
                "nodes": ["tools/registry.py"],
            },
            {
                "label": "Tool Definitions",
                "nodes": ["tools/*.py"],
            },
            {
                "label": "Tool Dispatch",
                "nodes": ["model_tools.py"],
            },
            {
                "label": "Consumers",
                "nodes": [
                    "run_agent.py",
                    "cli.py",
                    "batch_runner.py",
                    "environments/",
                ],
            },
        ],
        title="File Dependency Chain",
    )


def _convert_agent_turn_lifecycle(content: str) -> str | None:
    """Turn Lifecycle timeline for developer-guide/agent-loop."""
    if "run_conversation()" not in content:
        return None
    return lifecycle_timeline(
        [
            {"num": 1, "label": "Generate task_id"},
            {"num": 2, "label": "Load session history"},
            {"num": 3, "label": "Build prompt (system + user + context)"},
            {"num": 4, "label": "Resolve provider & model"},
            {"num": 5, "label": "Call LLM API"},
            {"num": 6, "label": "Parse response (content / tool_calls)"},
            {
                "num": 7,
                "label": "if tool_calls",
                "desc": "execute tools → append results → goto 5",
            },
            {"num": 8, "label": "Save assistant message to session"},
            {"num": 9, "label": "Return response to caller"},
        ],
        title="Turn Lifecycle (run_conversation)",
    )


def _convert_agent_interruptible(content: str) -> str | None:
    """Interruptible API Call branching flow for developer-guide/agent-loop."""
    if "main thread" not in content or "API thread" not in content:
        return None
    return flow_diagram(
        [
            "`AIAgent.run_conversation()`",
            "Spawn API thread",
            [
                "Main Thread: wait for response / interrupt / timeout",
                "API Thread: streaming LLM call",
            ],
            "Merge: return response or raise interruption",
        ],
        title="Interruptible API Call",
    )


def _convert_compression_dual(content: str) -> str | None:
    """Dual compression pipeline for developer-guide/context-compression-and-caching."""
    if "Gateway Session Hygiene" not in content or "threshold" not in content:
        return None
    return flow_diagram(
        [
            "Incoming conversation turns",
            "Check turn count against threshold",
            [
                "Below threshold: pass through unchanged",
                "Above threshold: trigger compression",
            ],
            "Summarize middle turns",
            "Rebuild session with compressed context",
        ],
        title="Dual Compression Pipeline",
    )


def _convert_compression_boundaries(content: str) -> str | None:
    """Compression zone boundaries for developer-guide/context-compression-and-caching."""
    if "protected first_n" not in content or "middle turns" not in content:
        return None
    return dependency_graph(
        [
            {
                "label": "Protected Zone",
                "nodes": ["system prompt", "first_n turns"],
            },
            {
                "label": "Compression Zone",
                "nodes": ["middle turns → summarized"],
            },
            {
                "label": "Recent Zone",
                "nodes": ["last N turns (uncompressed)"],
            },
        ],
        title="Compression Boundaries",
    )


def _convert_caching_breakpoints(content: str) -> str | None:
    """Caching strategy breakpoints for developer-guide/context-compression-and-caching."""
    if "system_and_3" not in content and "cache_control" not in content:
        return None
    return flow_diagram(
        [
            "System prompt (always cached)",
            "First N turns (cache breakpoint 1)",
            "Compressed middle context (cache breakpoint 2)",
            "Recent turns (dynamic, not cached)",
            "User turn + assistant response",
        ],
        title="Caching Strategy Breakpoints",
    )


def _convert_gateway_memory_routing(content: str) -> str | None:
    """Memory routing flow for developer-guide/gateway-internals."""
    if "MemoryManager" not in content or "provider" not in content:
        return None
    return flow_diagram(
        [
            "`AIAgent` initializes memory",
            "`MemoryManager` loads provider config",
            "Route to configured provider",
            [
                "Redis provider",
                "SQLite provider",
                "In-memory provider",
            ],
            "Store / retrieve memory entries",
        ],
        title="Memory Routing",
    )


def _convert_tools_dispatch(content: str) -> str | None:
    """Tool dispatch chain for developer-guide/tools-runtime."""
    if "handle_function_call" not in content or "registry.dispatch" not in content:
        return None
    return flow_diagram(
        [
            "LLM returns tool_calls",
            "`model_tools.handle_function_call()`",
            "Validate arguments against schema",
            "`registry.dispatch(tool_name, args)`",
            "Execute tool implementation",
            "Return result to conversation",
        ],
        title="Tool Dispatch Chain",
    )


def _convert_cron_tick_cycle(content: str) -> str | None:
    """Cron tick lifecycle for developer-guide/cron-internals."""
    if "lock" not in content or "load due jobs" not in content:
        return None
    return lifecycle_timeline(
        [
            {"num": 1, "label": "Acquire lock"},
            {"num": 2, "label": "Load due jobs"},
            {"num": 3, "label": "Resolve session & adapter"},
            {"num": 4, "label": "Run AIAgent conversation"},
            {"num": 5, "label": "Deliver response"},
            {"num": 6, "label": "Release lock / reschedule"},
        ],
        title="Cron Tick Cycle",
    )


def _convert_acp_boot_flow(content: str) -> str | None:
    """ACP boot sequence for developer-guide/acp-internals."""
    if "hermes acp" not in content or "entry.py" not in content:
        return None
    return flow_diagram(
        [
            "`hermes acp` command",
            "`entry.py` initializes",
            "Load adapter configuration",
            "Start ACP server",
            "Register tool handlers",
            "Ready for incoming requests",
        ],
        title="ACP Boot Sequence",
    )


def _convert_acp_session_lifecycle(content: str) -> str | None:
    """ACP session lifecycle for developer-guide/acp-internals."""
    if "new_session" not in content or "SessionState" not in content:
        return None
    return lifecycle_timeline(
        [
            {"num": 1, "label": "new_session", "desc": "Create session state"},
            {"num": 2, "label": "Initialize context", "desc": "Load system prompt"},
            {"num": 3, "label": "Process messages", "desc": "Handle incoming tool calls"},
            {"num": 4, "label": "Update SessionState", "desc": "Persist changes"},
            {"num": 5, "label": "End session", "desc": "Cleanup and finalize"},
        ],
        title="ACP Session Lifecycle",
    )


# ---------------------------------------------------------------------------
# Converter registry: slug → list of converter functions
# ---------------------------------------------------------------------------

_CONVERTERS: dict[str, list[Any]] = {
    "developer-guide/architecture": [
        _convert_arch_cli_flow,
        _convert_arch_gateway_flow,
        _convert_arch_cron_flow,
        _convert_arch_dependency_graph,
    ],
    "developer-guide/agent-loop": [
        _convert_agent_turn_lifecycle,
        _convert_agent_interruptible,
    ],
    "developer-guide/context-compression-and-caching": [
        _convert_compression_dual,
        _convert_compression_boundaries,
        _convert_caching_breakpoints,
    ],
    "developer-guide/gateway-internals": [
        _convert_gateway_memory_routing,
    ],
    "developer-guide/tools-runtime": [
        _convert_tools_dispatch,
    ],
    "developer-guide/cron-internals": [
        _convert_cron_tick_cycle,
    ],
    "developer-guide/acp-internals": [
        _convert_acp_boot_flow,
        _convert_acp_session_lifecycle,
    ],
}


# ---------------------------------------------------------------------------
# Main entry function
# ---------------------------------------------------------------------------


def convert_study_diagrams(html_content: str, slug: str) -> tuple[str, dict[str, int]]:
    """Enhanced diagram conversion for study edition.

    Finds all ``<pre><code>`` blocks with box-drawing/flow characters and:
    1. Skips directory-tree blocks (plain styled ``<pre>``).
    2. For known slugs, content-matches specific diagrams and converts them.
    3. For unmatched blocks, applies ``ascii-diagram-fallback`` class.

    Returns ``(processed_html, stats)``.
    """
    stats: dict[str, int] = {
        "detected": 0,
        "converted": 0,
        "fallback": 0,
    }

    converters = _CONVERTERS.get(slug, [])

    def _replace(m: re.Match) -> str:
        content = m.group(3)

        if not _has_box_chars(content):
            return m.group(0)

        # Directory trees are not diagrams
        if _is_directory_tree(content):
            return m.group(0)

        stats["detected"] += 1

        # Try slug-specific converters in order
        for converter in converters:
            result = converter(content)
            if result is not None:
                stats["converted"] += 1
                return result

        # Fallback: mark with class
        stats["fallback"] += 1
        return f'<pre class="ascii-diagram-fallback"><code>{content}</code></pre>'

    processed = re.sub(
        r"(<pre>)(<code[^>]*>)(.*?)(</code></pre>)",
        _replace,
        html_content,
        flags=re.DOTALL,
    )

    return processed, stats

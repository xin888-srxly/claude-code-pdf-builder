"""ASCII diagram detection and HTML conversion for EPUB."""

import re

# Box-drawing + flow arrows + structural chars
BOX_CHARS = set("┌┐└┘│─┬┴├┤┼╔╗╚╝║═╠╣╦╩╬▶►◄▼▲→↑↓←↔⇒⇐⇓⇑")

# Slugs whose diagrams get HTML conversion (everything else gets fallback class)
_HTML_CONVERT_SLUGS = {
    "developer-guide/architecture",
    "developer-guide/gateway-internals",
}


def detect_ascii_diagrams(html: str) -> list[tuple[int, int, str]]:
    """Find <pre><code> blocks containing box-drawing characters.

    Returns list of (start, end, content) tuples.
    """
    pattern = re.compile(r"(<pre><code[^>]*>)(.*?)(</code></pre>)", re.DOTALL)
    results: list[tuple[int, int, str]] = []
    for m in pattern.finditer(html):
        content = m.group(2)
        if _has_box_chars(content):
            results.append((m.start(), m.end(), content))
    return results


def _has_box_chars(text: str) -> bool:
    return any(c in BOX_CHARS for c in text)


def convert_diagrams_in_html(html: str, slug: str) -> tuple[str, dict[str, int]]:
    """Process HTML: convert known diagrams to HTML, mark rest as fallback.

    Returns (processed_html, stats).
    """
    stats = {
        "ascii_diagrams_detected": 0,
        "html_diagrams_converted": 0,
        "ascii_diagram_fallback": 0,
    }

    if slug in _HTML_CONVERT_SLUGS:
        converter = _get_converter(slug)
        html = _replace_diagrams(html, converter, stats)
        return html, stats

    # Mark all box-drawing code blocks as fallback
    html = re.sub(
        r"(<pre>)(<code[^>]*>)(.*?)(</code></pre>)",
        lambda m: _mark_fallback(m, stats),
        html,
        flags=re.DOTALL,
    )
    return html, stats


def _mark_fallback(m: re.Match, stats: dict) -> str:
    content = m.group(3)
    if _has_box_chars(content):
        stats["ascii_diagrams_detected"] += 1
        stats["ascii_diagram_fallback"] += 1
        return f'<pre class="ascii-diagram-fallback"><code>{content}</code></pre>'
    return m.group(0)


def _replace_diagrams(html: str, converter, stats: dict) -> str:
    """Replace box-drawing code blocks using the given converter function.

    Converter receives content text, returns HTML string or None to fall back.
    """
    def _replace(m: re.Match) -> str:
        content = m.group(3)
        if _has_box_chars(content):
            stats["ascii_diagrams_detected"] += 1
            converted = converter(content)
            if converted:
                stats["html_diagrams_converted"] += 1
                return converted
            stats["ascii_diagram_fallback"] += 1
            return f'<pre class="ascii-diagram-fallback"><code>{content}</code></pre>'
        return m.group(0)

    return re.sub(
        r"(<pre>)(<code[^>]*>)(.*?)(</code></pre>)",
        _replace,
        html,
        flags=re.DOTALL,
    )


def _get_converter(slug: str):
    if slug == "developer-guide/architecture":
        return _convert_architecture
    if slug == "developer-guide/gateway-internals":
        return _convert_gateway
    return None


def _convert_architecture(content: str) -> str | None:
    """Convert the System Overview ASCII diagram to HTML.

    Only converts the block that contains the System Overview table
    (identified by 'Entry Points' or '┌' box frame). Other blocks
    (directory trees, flow diagrams) return None to get fallback class.
    """
    if "Entry Points" not in content and "┌" not in content:
        return None

    return """<div class="arch-diagram">
<div class="arch-layer"><div class="arch-layer-title">Entry Points</div>
<div class="arch-nodes-row">
<div class="arch-node">CLI<br/><small>cli.py</small></div>
<div class="arch-node">Gateway<br/><small>gateway/run.py</small></div>
<div class="arch-node">ACP<br/><small>acp_adapter/</small></div>
</div>
<div class="arch-nodes-row">
<div class="arch-node">Batch Runner</div>
<div class="arch-node">API Server</div>
<div class="arch-node">Python Library</div>
</div>
</div>
<div class="arch-arrow">&#9660;</div>
<div class="arch-layer"><div class="arch-layer-title">AIAgent <small>(run_agent.py)</small></div>
<div class="arch-nodes-row">
<div class="arch-card"><strong>Prompt Builder</strong><br/><small>prompt_builder.py</small></div>
<div class="arch-card"><strong>Provider Resolution</strong><br/><small>runtime_provider.py</small></div>
<div class="arch-card"><strong>Tool Dispatch</strong><br/><small>model_tools.py</small></div>
</div>
<div class="arch-nodes-row">
<div class="arch-card">Compression &amp; Caching</div>
<div class="arch-card">3 API Modes<br/><small>chat_compl / codex_resp / anthropic</small></div>
<div class="arch-card">Tool Registry<br/><small>70+ tools, 28 toolsets</small></div>
</div>
</div>
<div class="arch-arrow">&#9660;</div>
<div class="arch-nodes-row">
<div class="arch-card"><strong>Session Storage</strong><br/><small>SQLite + FTS5</small><br/>hermes_state.py<br/>gateway/session.py</div>
<div class="arch-card"><strong>Tool Backends</strong><br/><small>Terminal (7), Browser (5), Web (4)</small><br/>MCP (dynamic), File, Vision</div>
</div>
</div>"""


def _convert_gateway(content: str) -> str | None:
    """Convert the Gateway architecture ASCII diagram to HTML.

    Only converts the block containing the Gateway diagram structure.
    """
    if "GatewayRunner" not in content and "Adapter" not in content:
        return None

    return """<div class="arch-diagram">
<div class="arch-layer"><div class="arch-layer-title">GatewayRunner</div>
<div class="arch-nodes-row">
<div class="arch-node">Telegram Adapter</div>
<div class="arch-node">Discord Adapter</div>
<div class="arch-node">Slack Adapter</div>
</div>
<div class="arch-arrow">&#9660;</div>
<div class="arch-card" style="text-align:center">_handle_message()</div>
<div class="arch-arrow">&#9660;</div>
<div class="arch-nodes-row">
<div class="arch-card">Slash command dispatch</div>
<div class="arch-card">AIAgent creation</div>
<div class="arch-card">Queue / BG sessions</div>
</div>
<div class="arch-arrow">&#9660;</div>
<div class="arch-card" style="text-align:center"><strong>SessionStore</strong><br/><small>SQLite persistence</small></div>
</div>
</div>"""

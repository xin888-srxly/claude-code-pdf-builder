"""Callout/admonition conversion for study EPUB.

Converts two Markdown callout patterns into styled HTML divs.
Runs BEFORE ``md_to_html()`` so inner content is rendered as proper HTML.

Pattern 1 -- Docusaurus ``:::type`` blocks:
    :::tip
    Content here.
    :::

    With optional label:
    :::warning[Keep your token safe]
    Content here.
    :::

Pattern 2 -- Blockquote ``> **Type:**`` blocks:
    > **Info:** Some message
    >
    > Continued line.
"""

import re

import markdown

_CALLOUT_TYPES = frozenset(
    {"tip", "warning", "info", "note", "caution", "danger", "important"}
)

# Regex for Docusaurus-style :::type, :::type[label], or :::type Label blocks.
# Group 1: type (lowercase word)
# Group 2: optional label text (bare text, [label], or empty)
# Group 3: inner content (everything between opening and closing :::)
_DOCUSAURUS_RE = re.compile(
    r"^:::(" + "|".join(_CALLOUT_TYPES) + r")[ \t]*(.*?)\s*\n(.*?)\n:::",
    re.MULTILINE | re.DOTALL,
)

# Regex for blockquote callout opening line.
# Two valid forms (colon placement differs):
#   > **Type:** rest   (colon inside bold markers: Type:**)
#   > **Type**: rest   (colon after bold markers: Type**:)
# Group 1: Type word
# Group 2: rest of first line after the colon+space
_BLOCKQUOTE_OPEN_RE = re.compile(
    r"^>\s+\*\*("
    + "|".join(t.title() for t in _CALLOUT_TYPES)
    + r")(?::\*\*|\*\*:)\s?(.*)$",
    re.MULTILINE,
)


def convert_all_callouts(md_text: str) -> str:
    """Convert all callout patterns to styled HTML divs.

    Processes Docusaurus ``:::type`` blocks first, then blockquote
    ``> **Type:**`` blocks.  Non-matching blockquotes are left untouched.
    """
    text = _convert_docusaurus_callouts(md_text)
    text = _convert_blockquote_callouts(text)
    return text


# ---------------------------------------------------------------------------
# Docusaurus :::type blocks
# ---------------------------------------------------------------------------


def _convert_docusaurus_callouts(text: str) -> str:
    """Convert Docusaurus ``:::type`` admonition blocks to HTML callout divs.

    Handles ``:::type`` and ``:::type[label]`` variants.  The inner content
    is rendered through ``markdown.markdown()`` so inline code, links, and
    other markup inside the callout are preserved.
    """

    def _replace(m: re.Match[str]) -> str:
        callout_type = m.group(1).lower()
        raw_label = m.group(2) or ""  # e.g. "[Keep safe]", "Label text", or ""
        content = m.group(3).strip()

        label_text = callout_type.title()
        custom_label = ""
        if raw_label.startswith("[") and raw_label.endswith("]"):
            custom_label = raw_label[1:-1].strip()
        elif raw_label.strip():
            custom_label = raw_label.strip()
        if custom_label:
            label_text = f"{callout_type.title()}: {custom_label}"

        rendered = _render_content(content)
        return (
            f'<div class="callout callout-{callout_type}">'
            f'<span class="callout-label">{label_text}</span>'
            f"{rendered}</div>"
        )

    return _DOCUSAURUS_RE.sub(_replace, text)


# ---------------------------------------------------------------------------
# Blockquote > **Type:** blocks
# ---------------------------------------------------------------------------


def _convert_blockquote_callouts(text: str) -> str:
    """Convert blockquote-style ``> **Type:**`` callouts to HTML divs.

    Only blockquotes whose first bold-word-colon matches a known callout type
    are converted.  All other blockquotes (including ``> **Hermes:**`` or
    plain ``> some quote``) are left untouched.
    """
    lines = text.split("\n")
    result: list[str] = []
    idx = 0

    while idx < len(lines):
        line = lines[idx]

        # Try to match a callout-opening blockquote line
        open_match = _BLOCKQUOTE_OPEN_RE.match(line)
        if open_match:
            callout_type = open_match.group(1).lower()
            first_line_rest = open_match.group(2).strip()

            # Collect all consecutive blockquote lines that belong to this callout
            content_lines: list[str] = []
            if first_line_rest:
                content_lines.append(first_line_rest)
            idx += 1

            while idx < len(lines):
                bq_line = lines[idx]
                # Continue while line starts with "> " or is an empty blockquote ">"
                if bq_line.startswith("> ") or bq_line == ">":
                    # Strip the leading "> " or ">"
                    stripped = bq_line[1:]
                    if stripped.startswith(" "):
                        stripped = stripped[1:]
                    content_lines.append(stripped)
                    idx += 1
                else:
                    break

            content = "\n".join(content_lines).strip()
            label_text = callout_type.title()
            rendered = _render_content(content)
            result.append(
                f'<div class="callout callout-{callout_type}">'
                f'<span class="callout-label">{label_text}</span>'
                f"{rendered}</div>"
            )
        else:
            result.append(line)
            idx += 1

    return "\n".join(result)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _render_content(content: str) -> str:
    """Render Markdown content to HTML for embedding inside a callout div.

    Empty content produces an empty string so we don't inject a bare ``<p>``.
    """
    if not content:
        return ""
    return markdown.markdown(
        content,
        extensions=["tables", "fenced_code", "smarty"],
    )

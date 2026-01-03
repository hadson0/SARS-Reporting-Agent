"""Markdown to HTML conversion with embedded Plotly charts."""

import re
from datetime import datetime
from pathlib import Path

import markdown
import structlog

log = structlog.get_logger()

TEMPLATE_PATH = Path(__file__).parent.parent / "templates" / "report_template.html"
CHART_FILES = [
    "daily_cases_30d.html",
    "monthly_cases_12m.html",
    "rolling_avg_7d.html",
    "cases_by_uf.html",
]


def _load_template() -> str:
    """Load HTML template from disk.

    Returns:
        The HTML template content as a string.
    """
    return TEMPLATE_PATH.read_text(encoding="utf-8")


def _strip_first_h1(md_content: str) -> str:
    """Remove the first H1 heading since template already has the title.

    Args:
        md_content: The markdown content to process.

    Returns:
        Markdown content with the first H1 heading removed.
    """
    lines = md_content.split("\n")
    result = []
    found_first_h1 = False

    for line in lines:
        if not found_first_h1 and line.strip().startswith("# "):
            found_first_h1 = True
            continue
        result.append(line)

    return "\n".join(result)


def _strip_generated_date_line(md_content: str) -> str:
    """Remove 'Relatório gerado em...' line since footer already has this info.

    Args:
        md_content: The markdown content to process.

    Returns:
        Markdown content with the generated date line removed.
    """
    lines = md_content.split("\n")
    result = [line for line in lines if "Relatório gerado em" not in line]
    return "\n".join(result)


def _fix_markdown_tables(md_content: str) -> str:
    """Ensure blank lines around markdown tables for proper parsing.

    Args:
        md_content: The markdown content to process.

    Returns:
        Markdown content with blank lines added around tables.
    """
    lines = md_content.split("\n")
    result = []

    for i, line in enumerate(lines):
        stripped = line.strip()
        is_table_line = stripped.startswith("|") and "|" in stripped[1:]

        if is_table_line and result:
            prev_line = result[-1].strip()
            if prev_line and not prev_line.startswith("|"):
                result.append("")

        result.append(line)

        if is_table_line and i + 1 < len(lines):
            next_line = lines[i + 1].strip()
            if next_line and not next_line.startswith("|"):
                result.append("")

    return "\n".join(result)


def _extract_inline_references(md_content: str) -> tuple[str, list[dict[str, str]]]:
    """Extract inline markdown links (not images) and convert to numbered references.

    Args:
        md_content: The markdown content containing inline links.

    Returns:
        A tuple of (processed content with numbered refs, list of reference dicts).
    """
    references: list[dict[str, str]] = []
    seen_urls: dict[str, int] = {}

    def replace_link(match: re.Match) -> str:
        """Replace markdown link with numbered reference."""
        full_match = match.group(0)
        prefix = match.group(1)
        text = match.group(2)
        url = match.group(3)

        if prefix == "!":
            return full_match

        if not url.startswith(("http://", "https://")):
            return full_match

        if url in seen_urls:
            ref_num = seen_urls[url]
        else:
            ref_num = len(references) + 1
            seen_urls[url] = ref_num

            title = _extract_title_from_url(url)
            references.append(
                {
                    "num": str(ref_num),
                    "title": title,
                    "url": url,
                }
            )

        return f"{prefix}[{ref_num}]"

    pattern = r"(.?)(\[[^\]]+\])\(([^)]+)\)"
    processed_content = re.sub(pattern, replace_link, md_content)
    processed_content = re.sub(r"\(\[(\d+)\]\)", r"[\1]", processed_content)

    return processed_content, references


def _extract_title_from_url(url: str) -> str:
    """Extract readable title from URL path.

    Args:
        url: The URL to extract a title from.

    Returns:
        A human-readable title derived from the URL path.
    """
    try:
        from urllib.parse import urlparse, unquote

        parsed = urlparse(url)
        path = unquote(parsed.path)

        segments = [
            s
            for s in path.split("/")
            if s and s not in ("noticia", "saude", "nacional", "brasil")
        ]

        if segments:
            title_segment = segments[-1]
            title_segment = re.sub(r"\.(html|ghtml|htm|php)$", "", title_segment)
            title = title_segment.replace("-", " ").replace("_", " ")
            if len(title) > 80:
                title = title[:77] + "..."
            return title.title()
        return parsed.netloc
    except (ValueError, AttributeError):
        return url


def _build_references_html(references: list[dict[str, str]]) -> str:
    """Generate styled HTML for references section.

    Args:
        references: List of reference dicts with 'num', 'title', and 'url' keys.

    Returns:
        HTML string for the references section, or empty string if no references.
    """
    if not references:
        return ""

    items_html = ""
    for ref in references:
        url_html = (
            f'<a href="{ref["url"]}" target="_blank" class="reference-url">{ref["url"]}</a>'
            if ref.get("url")
            else ""
        )
        items_html += f"""
        <div class="reference-item">
            <span class="reference-number">[{ref["num"]}]</span>
            <div class="reference-content">
                <div class="reference-title">{ref["title"]}</div>
                {url_html}
            </div>
        </div>
        """

    return f"""
    <div class="references-section">
        <h2>Referências e Fontes</h2>
        {items_html}
    </div>
    """


def _embed_charts(html_content: str, output_dir: Path) -> str:
    """Replace chart image tags with Plotly iframes.

    Args:
        html_content: The HTML content with image tags to replace.
        output_dir: Directory where chart HTML files are located.

    Returns:
        HTML content with image tags replaced by iframe embeds.
    """
    for chart_file in CHART_FILES:
        chart_path = output_dir / chart_file
        if not chart_path.exists():
            log.warning("chart_file_not_found", chart_file=chart_file)
            continue

        pattern = rf'<img[^>]*src="{re.escape(chart_file)}"[^>]*/?\s*>'

        iframe_html = f"""
        <div class="chart-container">
            <iframe src="{chart_file}" frameborder="0"
                    style="width: 100%; height: 500px; border-radius: 8px;">
            </iframe>
        </div>
        """
        html_content = re.sub(pattern, iframe_html, html_content)

    return html_content


def _convert_markdown_to_html(md_content: str) -> str:
    """Convert markdown to HTML with tables and code blocks.

    Args:
        md_content: The markdown content to convert.

    Returns:
        HTML string with tables and fenced code blocks rendered.
    """
    return markdown.markdown(
        md_content,
        extensions=["tables", "fenced_code"],
    )


def _colorize_table_values(html_content: str) -> str:
    """Add color classes to table cells with positive/negative percentage values.

    Args:
        html_content: The HTML content with table cells to colorize.

    Returns:
        HTML with 'positive' or 'negative' classes added to percentage cells.
    """

    def colorize_cell(match: re.Match) -> str:
        """Apply CSS class to cell based on positive/negative value prefix."""
        full_tag = match.group(0)
        content = match.group(1)
        stripped = content.strip()

        if re.match(r"^\+\d", stripped):
            return f'<td class="positive">{content}</td>'
        elif re.match(r"^[-−]\d", stripped):
            return f'<td class="negative">{content}</td>'
        return full_tag

    pattern = r"<td>([^<]*)</td>"
    return re.sub(pattern, colorize_cell, html_content)


def generate_html_report(md_content: str, output_dir: Path) -> dict[str, str | int]:
    """Transform markdown report into styled HTML with embedded charts.

    Args:
        md_content: The markdown report content to convert.
        output_dir: Directory where the HTML file and charts are located.

    Returns:
        Dict with 'status', 'output_path', and 'references_count' keys.
    """
    output_dir = Path(output_dir)
    log.info("html_conversion_started", output_dir=str(output_dir))

    md_content = _strip_first_h1(md_content)
    md_content = _strip_generated_date_line(md_content)
    md_content = _fix_markdown_tables(md_content)
    content_with_refs, references = _extract_inline_references(md_content)
    html_body = _convert_markdown_to_html(content_with_refs)
    html_body = _colorize_table_values(html_body)
    html_body = _embed_charts(html_body, output_dir)
    references_html = _build_references_html(references)

    template = _load_template()
    footer_text = f"Gerado automaticamente em {datetime.now().strftime('%d/%m/%Y às %H:%M')} | Dados: DATASUS OpenDATASUS"

    final_html = (
        template.replace("{{CONTENT}}", html_body)
        .replace("{{REFERENCES_SECTION}}", references_html)
        .replace("{{FOOTER_TEXT}}", footer_text)
    )

    output_path = output_dir / "relatorio_srag.html"
    output_path.write_text(final_html, encoding="utf-8")
    log.info("html_conversion_completed", output_path=str(output_path))

    return {
        "status": "success",
        "output_path": str(output_path),
        "references_count": len(references),
    }

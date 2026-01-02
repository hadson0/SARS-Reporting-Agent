"""HTML Conversion Module.

Converts Markdown reports to beautiful HTML with embedded Plotly charts.
"""

import re
from pathlib import Path

# Modern dark theme HTML template
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boletim Epidemiológico — SRAG</title>
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-primary: #0f172a;
            --bg-secondary: #1e293b;
            --bg-card: #1e293b;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent-blue: #3b82f6;
            --accent-green: #10b981;
            --accent-amber: #f59e0b;
            --accent-red: #ef4444;
            --border-color: #334155;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.7;
            min-height: 100vh;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }

        header {
            background: linear-gradient(135deg, var(--bg-secondary) 0%, #0f172a 100%);
            border-bottom: 1px solid var(--border-color);
            padding: 3rem 0;
            margin-bottom: 2rem;
        }

        header h1 {
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-green));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
        }

        header .subtitle {
            color: var(--text-secondary);
            font-size: 1.1rem;
        }

        .content {
            background: var(--bg-card);
            border-radius: 16px;
            padding: 2.5rem;
            margin-bottom: 2rem;
            border: 1px solid var(--border-color);
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
        }

        h2 {
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--accent-blue);
            margin: 2rem 0 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--border-color);
        }

        h2:first-child {
            margin-top: 0;
        }

        h3 {
            font-size: 1.2rem;
            font-weight: 600;
            color: var(--text-primary);
            margin: 1.5rem 0 0.75rem;
        }

        p {
            margin-bottom: 1rem;
            color: var(--text-secondary);
        }

        strong {
            color: var(--text-primary);
            font-weight: 600;
        }

        .chart-container {
            background: var(--bg-primary);
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1.5rem 0;
            border: 1px solid var(--border-color);
        }

        .chart-container .chart-title {
            font-size: 0.9rem;
            color: var(--text-secondary);
            margin-bottom: 1rem;
            font-style: italic;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 1.5rem 0;
            font-size: 0.95rem;
        }

        th, td {
            padding: 0.875rem 1rem;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }

        th {
            background: var(--bg-primary);
            font-weight: 600;
            color: var(--accent-blue);
            text-transform: uppercase;
            font-size: 0.8rem;
            letter-spacing: 0.05em;
        }

        tr:hover td {
            background: rgba(59, 130, 246, 0.05);
        }

        .positive {
            color: var(--accent-green);
        }

        .negative {
            color: var(--accent-red);
        }

        ul, ol {
            margin: 1rem 0 1rem 1.5rem;
            color: var(--text-secondary);
        }

        li {
            margin-bottom: 0.5rem;
        }

        a {
            color: var(--accent-blue);
            text-decoration: none;
            transition: color 0.2s;
        }

        a:hover {
            color: var(--accent-green);
            text-decoration: underline;
        }

        .footer {
            text-align: center;
            padding: 2rem;
            color: var(--text-secondary);
            font-size: 0.9rem;
            border-top: 1px solid var(--border-color);
            margin-top: 2rem;
        }

        blockquote {
            border-left: 4px solid var(--accent-blue);
            padding-left: 1rem;
            margin: 1rem 0;
            color: var(--text-secondary);
            font-style: italic;
        }

        em {
            color: var(--text-secondary);
            font-style: italic;
        }

        @media (max-width: 768px) {
            .container {
                padding: 1rem;
            }

            header h1 {
                font-size: 1.75rem;
            }

            .content {
                padding: 1.5rem;
            }

            table {
                font-size: 0.85rem;
            }

            th, td {
                padding: 0.5rem;
            }
        }
    </style>
</head>
<body>
    <header>
        <div class="container">
            <h1> Boletim Epidemiológico — SRAG</h1>
            <p class="subtitle">Síndrome Respiratória Aguda Grave | Brasil</p>
        </div>
    </header>

    <main class="container">
        <div class="content">
            {{CONTENT}}
        </div>
    </main>

    <footer class="footer">
        <p>{{FOOTER_TEXT}}</p>
    </footer>
</body>
</html>"""


def _markdown_to_html(markdown: str) -> str:
    """Convert Markdown content to HTML."""
    html = markdown

    html = re.sub(r'^#\s+Boletim Epidemiológico.*?\n', '', html, flags=re.MULTILINE)

    # Convert headers
    html = re.sub(r'^##\s+(.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^###\s+(.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)

    # Preserve image references
    html = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', r'{{IMG:\1::\2}}', html)

    # Convert bold
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)

    # Convert italic
    html = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', html)

    # Convert markdown links [text](url)
    html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2" target="_blank">\1</a>', html)

    # Convert bare URL links [https://...]
    html = re.sub(
        r'\[(https?://[^\]]+)\]',
        r'<a href="\1" target="_blank">link</a>',
        html
    )

    # Restore image placeholders
    html = re.sub(r'\{\{IMG:([^:]*?)::([^}]+?)\}\}', r'<div class="image-placeholder" data-title="\1" data-src="\2"></div>', html)

    # Convert tables
    def convert_table(match: re.Match) -> str:
        lines = match.group(0).strip().split('\n')
        if len(lines) < 2:
            return match.group(0)

        table_html = '<table>\n<thead>\n<tr>'
        # Header row
        headers = [cell.strip() for cell in lines[0].split('|') if cell.strip()]
        for header in headers:
            table_html += f'<th>{header}</th>'
        table_html += '</tr>\n</thead>\n<tbody>\n'

        # Data rows 
        for line in lines[2:]:
            if line.strip():
                cells = [cell.strip() for cell in line.split('|') if cell.strip()]
                table_html += '<tr>'
                for cell in cells:
                    # Color positive/negative values
                    cell_class = ''
                    if '+' in cell and '%' in cell:
                        cell_class = ' class="positive"'
                    elif '-' in cell and '%' in cell:
                        cell_class = ' class="negative"'
                    table_html += f'<td{cell_class}>{cell}</td>'
                table_html += '</tr>\n'
        table_html += '</tbody>\n</table>'
        return table_html

    # Find tables
    html = re.sub(r'(\|[^\n]+\|[\n])+', convert_table, html)

    # Convert unordered lists
    def convert_ul(match: re.Match) -> str:
        items = re.findall(r'^[-*]\s+(.+)$', match.group(0), re.MULTILINE)
        if items:
            return '<ul>\n' + '\n'.join(f'<li>{item}</li>' for item in items) + '\n</ul>'
        return match.group(0)

    html = re.sub(r'(^[-*]\s+.+$\n?)+', convert_ul, html, flags=re.MULTILINE)

    # Convert numbered lists
    def convert_ol(match: re.Match) -> str:
        items = re.findall(r'^\d+\.\s+(.+)$', match.group(0), re.MULTILINE)
        if items:
            return '<ol>\n' + '\n'.join(f'<li>{item}</li>' for item in items) + '\n</ol>'
        return match.group(0)

    html = re.sub(r'(^\d+\.\s+.+$\n?)+', convert_ol, html, flags=re.MULTILINE)

    # Convert paragraphs
    lines = html.split('\n')
    result = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith('<') and not stripped.startswith('|'):
            result.append(f'<p>{stripped}</p>')
        else:
            result.append(line)
    html = '\n'.join(result)

    # Clean up empty paragraphs
    html = re.sub(r'<p>\s*</p>', '', html)

    return html


def _embed_charts(html: str, output_dir: Path) -> str:
    """Replace image placeholders with embedded Plotly charts."""
    chart_files = {
        "daily_cases_30d": output_dir / "daily_cases_30d.html",
        "monthly_cases_12m": output_dir / "monthly_cases_12m.html",
        "rolling_avg_7d": output_dir / "rolling_avg_7d.html",
        "year_comparison": output_dir / "year_comparison.html",
    }

    for chart_name, chart_path in chart_files.items():
        # Match the image placeholder format
        pattern = rf'<div class="image-placeholder" data-title="([^"]*)" data-src="[^"]*{chart_name}\.(png|html)"></div>'

        if chart_path.exists():
            chart_html = chart_path.read_text(encoding="utf-8")

            # Use a function for replacement to avoid regex escape issues in chart HTML
            def make_replacement(match: re.Match, chart_content: str = chart_html) -> str:
                title = match.group(1)
                return f'''<div class="chart-container">
                <div class="chart-title">{title}</div>
                {chart_content}
            </div>'''

            html = re.sub(pattern, make_replacement, html)
        else:
            # Chart not found, show placeholder
            html = re.sub(
                pattern,
                f'<div class="chart-container"><p>Gráfico não disponível: {chart_name}</p></div>',
                html
            )

    # Remove caption paragraphs
    html = re.sub(r'<p><em>Figura\s+\d+:[^<]+</em></p>', '', html)

    return html


def generate_html_report(markdown_content: str, output_dir: Path) -> str:
    """Convert Markdown report to beautiful HTML with embedded Plotly charts.

    Args:
        markdown_content: The complete Markdown report content.
        output_dir: Path to the output directory containing charts.

    Returns:
        Status message.
    """
    from datetime import datetime

    try:
        # Extract date from markdown
        date_match = re.search(r'Relatório gerado em (\d{2}/\d{2}/\d{4})', markdown_content)
        if date_match:
            report_date = date_match.group(1)
        else:
            report_date = datetime.now().strftime("%d/%m/%Y")

        # Convert markdown to HTML
        content_html = _markdown_to_html(markdown_content)

        # Remove the "Relatório gerado em" line from content
        content_html = re.sub(
            r'<p>Relatório gerado em \d{2}/\d{2}/\d{4}\.?</p>',
            '',
            content_html
        )

        # Embed Plotly charts
        content_html = _embed_charts(content_html, output_dir)

        # Generate full HTML page
        full_html = HTML_TEMPLATE.replace("{{CONTENT}}", content_html)
        full_html = full_html.replace(
            "{{FOOTER_TEXT}}",
            f"Relatório gerado automaticamente pelo SARS Reporting Agent em {report_date}"
        )

        # Save HTML file
        html_path = output_dir / "relatorio_srag.html"
        html_path.write_text(full_html, encoding="utf-8")

        return f"HTML report generated: {html_path}"

    except Exception as e:
        return f"Error converting to HTML: {e}"

# SARS Reporting Agent

AI-powered epidemiological analysis for Brazilian SARS surveillance data.

## Quick Start

```bash
# Install dependencies
uv sync

# Configure .env
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...

# Ingest data
uv run python -m src.ingest

# Run agent (production mode)
uv run python -m src.main

# Run agent (development mode - verbose)
uv run python -m src.main --dev
```

## Modes

| Mode | Command | Description |
|------|---------|-------------|
| **Production** | `uv run python -m src.main` | Minimal logging, optimized for speed |
| **Development** | `uv run python -m src.main --dev` | Verbose logging, detailed agent output |

You can also set `DEV_MODE=true` in `.env` for persistent dev mode.

## Architecture

```
src/
├── main.py       # Entry point with mode handling
├── config.py     # Settings, paths, timestamped output dirs
├── agents.py     # 5 agents, tasks, orchestration
├── ingest.py     # Data ingestion
└── tools/
    ├── database.py       # DuckDB queries
    ├── news.py           # Tavily search
    ├── visualization.py  # Plotly charts & statistics
    └── html_converter.py # Markdown → HTML conversion
```

## Pipeline

| Agent | Role |
|-------|------|
| **Data Analyst** | Extract data, calculate rates, perform statistical analysis, generate 4 interactive charts |
| **News Researcher** | Find Brazilian health news context |
| **Lead Editor** | Write comprehensive report in Portuguese (Markdown) |
| **Quality Reviewer** | Review report, fix errors, ensure accuracy |
| **HTML Designer** | Convert to beautiful HTML with embedded Plotly charts |

## Tools

| Tool | Description |
|------|-------------|
| `crew_query_sars_db` | Execute SQL on DuckDB database |
| `crew_search_news` | Search Tavily for health news |
| `generate_sars_charts` | Generate 4 interactive Plotly HTML charts |
| `calculate_statistics` | Trend analysis & growth rates |
| `calculate_rates_comparison` | Year-over-year comparison |
| `convert_report_to_html` | Convert Markdown to styled HTML with embedded charts |

## Output

Each run creates a timestamped folder:

```
outputs/
└── 2026-01-02_14-30-45/
    ├── relatorio_srag.md      # Markdown report
    ├── relatorio_srag.html    # Styled HTML report (primary output)
    ├── daily_cases_30d.html   # Interactive daily cases chart
    ├── monthly_cases_12m.html # Interactive monthly cases chart
    ├── rolling_avg_7d.html    # 7-day moving average chart
    └── year_comparison.html   # Year-over-year comparison chart
```

## Report Sections

1. **Resumo Executivo** - Key findings and overall situation
2. **Análise Estatística** - Detailed metrics with interpretation
3. **Visualizações** - 4 interactive charts with explanatory captions
4. **Contexto Epidemiológico** - News integration with citations
5. **Conclusões e Recomendações** - Actionable insights

## Features

- ✨ **Interactive Charts** - Plotly-powered visualizations with hover effects
- 🎨 **Beautiful HTML** - Dark theme, responsive design, professional styling
- 📁 **Organized Output** - Timestamped folders for each run
- ✓ **Quality Assurance** - Automated review and error correction
- 📊 **Statistical Analysis** - Trends, seasonality, growth rates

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
├── config.py     # Settings, paths, mode detection
├── agents.py     # 4 agents, tasks, orchestration
├── ingest.py     # Data ingestion
└── tools/
    ├── database.py       # DuckDB queries
    ├── news.py           # Tavily search
    └── visualization.py  # Charts & statistics
```

## Pipeline

| Agent | Role |
|-------|------|
| **Data Analyst** | Extract data, calculate rates, perform statistical analysis, generate 4 charts |
| **News Researcher** | Find Brazilian health news context |
| **Lead Editor** | Write comprehensive report in Portuguese |
| **Quality Reviewer** | Review report, fix errors, ensure accuracy |

## Tools

| Tool | Description |
|------|-------------|
| `crew_query_sars_db` | Execute SQL on DuckDB database |
| `crew_search_news` | Search Tavily for health news |
| `generate_sars_charts` | Generate 4 PNG charts |
| `calculate_statistics` | Trend analysis & growth rates |
| `calculate_rates_comparison` | Year-over-year comparison |

## Output

```
outputs/
├── relatorio_srag.md      # Complete reviewed report
├── daily_cases_30d.png    # Daily cases trend
├── monthly_cases_12m.png  # Monthly cases bars
├── rolling_avg_7d.png     # 7-day moving average
└── year_comparison.png    # Year-over-year comparison
```

## Report Sections

1. **Resumo Executivo** - Key findings and overall situation
2. **Análise Estatística** - Detailed metrics with interpretation
3. **Visualizações** - 4 charts with explanatory captions
4. **Contexto Epidemiológico** - News integration with citations
5. **Conclusões e Recomendações** - Actionable insights

## Quality Assurance

The final QA agent automatically checks:
- ✓ Date accuracy (uses current date)
- ✓ Number formatting (Brazilian format)
- ✓ Data consistency
- ✓ Complete sections
- ✓ Chart references
- ✓ Citation URLs
- ✓ Portuguese grammar

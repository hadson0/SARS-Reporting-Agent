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

# Run agent
uv run python -m src.main
```

## Architecture

```
src/
├── main.py       # Entry point
├── config.py     # Settings & paths
├── agents.py     # Agents, tasks, orchestration
├── ingest.py     # Data ingestion
└── tools/
    ├── database.py       # DuckDB queries
    ├── news.py           # Tavily search
    └── visualization.py  # Charts
```

## Pipeline

1. **Data Analyst**: Extract data, calculate rates, generate charts
2. **News Researcher**: Find Brazilian health news context
3. **Lead Editor**: Write formal report in Portuguese

## Output

- `outputs/daily_cases_30d.png`
- `outputs/monthly_cases_12m.png`
- `outputs/relatorio_srag.md`

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776ab?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/CrewAI-0.86+-FF6B6B?style=for-the-badge&logo=robot&logoColor=white" alt="CrewAI">
  <img src="https://img.shields.io/badge/LangChain-0.3+-1C3C3C?style=for-the-badge&logo=chainlink&logoColor=white" alt="LangChain">
  <img src="https://img.shields.io/badge/DuckDB-1.0+-FFC107?style=for-the-badge&logo=duckdb&logoColor=black" alt="DuckDB">
  <img src="https://img.shields.io/badge/Plotly-5.24+-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" alt="Plotly">
</p>

<h1 align="center">🦠 SARS Reporting Agent</h1>

## Overview

**SARS Reporting Agent** is a Gen AI solution that uses the **Orchestrator pattern** to analyze DATASUS epidemiological data and correlate it with real-time health news from Brazil. The system automatically generates reports in **Brazilian Portuguese** with interactive charts and statistical analysis.

## Features

- Multi-agent orchestration with CrewAI
- Plotly interactive charts
- Tavily-powered news search
- Brazilian health sources
- Statistical Analysis

## Architecture

### System Overview

```mermaid
flowchart LR
    subgraph Input["📥 Data Sources"]
        CSV[("DATASUS<br/>CSV Files")]
        NEWS["Tavily API"]
    end

    subgraph Storage["Storage"]
        INGEST["ingest.py"]
        DB[("DuckDB")]
    end

    subgraph Tools["Tools"]
        SQL["Database"]
        VIZ["Visualization"]
        STATS["Statistics"]
        SEARCH["News Search"]
    end

    subgraph Core["AI Core"]
        AGENTS["CrewAI<br/>Agents"]
        LLM["GPT-4o"]
    end

    subgraph Output["Output"]
        MD["Markdown"]
        CHARTS["Charts"]
        HTML["HTML Converter"]
        FINAL["Final Report"]
    end

    CSV --> INGEST --> DB
    DB --> SQL
    NEWS --> SEARCH

    AGENTS <-.-> SQL
    AGENTS <-.-> VIZ
    AGENTS <-.-> STATS
    AGENTS <-.-> SEARCH
    AGENTS <--> LLM

    AGENTS --> MD
    AGENTS --> CHARTS
    MD --> HTML --> FINAL
    CHARTS --> FINAL

    style Input fill:#1e3a5f,stroke:#3b82f6,color:#fff
    style Storage fill:#4a3728,stroke:#f59e0b,color:#fff
    style Tools fill:#1f3d4a,stroke:#06b6d4,color:#fff
    style Core fill:#3b1f5f,stroke:#8b5cf6,color:#fff
    style Output fill:#1f4f3f,stroke:#10b981,color:#fff
```

### Agents

| Agent | Role | LLM | Tools |
|-------|------|-----|-------|
| **Data Analyst** | Extract data, calculate rates, generate charts | GPT-4o | `crew_query_sars_db`, `generate_sars_charts`, `generate_uf_chart`, `calculate_statistics`, `calculate_rates_comparison` |
| **News Researcher** | Find relevant Brazilian health news | GPT-4o-mini | `crew_search_news` |
| **Lead Editor** | Write comprehensive PT-BR report | GPT-4o | — |
| **Quality Reviewer** | Review, validate, and fix errors | GPT-4o-mini | — |

## Installation

### Prerequisites

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager
- OpenAI API key
- Tavily API key

### Step-by-Step Setup

```bash
# 1 Install dependencies with uv
uv sync

# 2 Create environment file
cp .env.example .env

# 3 Configure API keys
nano .env

# 4 Download DATASUS data to data/raw/

# 5 Ingest data into DuckDB
uv run python -m src.ingest

# 6 Run application
uv run python -m src.main
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Required API Keys
OPENAI_API_KEY=sk-your-openai-api-key
TAVILY_API_KEY=tvly-your-tavily-api-key

# Model Configuration (Optional)
MODEL_NAME=gpt-4o           # Primary model for analysis
MODEL_NAME_MINI=gpt-4o-mini # Secondary model for QA

# Development Mode (Optional)
DEV_MODE=false              # Set to 'true' for verbose logging
```

## Usage

### Commands

| Mode | Command | Description |
|------|---------|-------------|
| **Production** | `uv run python -m src.main` | Minimal logging |
| **Development** | `uv run python -m src.main --dev` | Verbose logging, detailed agent output |
| **Ingest Data** | `uv run python -m src.ingest` | Load CSV files into DuckDB |

```bash
# Step 1: Ensure data is ingested
uv run python -m src.ingest

# Step 2: Run the agent
uv run python -m src.main
```

## Output

### Output Structure

Each run creates a timestamped folder with all artifacts:

```
outputs/
└── 2026-01-01_01-01-01/
    ├── relatorio_srag.md        # Markdown report
    ├── relatorio_srag.html      # Styled HTML report
    ├── daily_cases_30d.html     # Daily cases with slider
    ├── monthly_cases_12m.html   # Monthly trend with projection
    ├── rolling_avg_7d.html      # 7/14-day moving averages
    └── cases_by_uf.html         # State-level with region filter
```

## Tools

### Database Tools

| Tool | Function | Description |
|------|----------|-------------|
| `crew_query_sars_db` | `query: str → str` | Execute read-only SQL on `sars_data` table |

**Key Columns:**
- `DT_NOTIFIC` — Notification date (DATE)
- `EVOLUCAO` — Outcome (`'1'`=Cure, `'2'`=Death)
- `UTI` — ICU admission (`'1'`=Yes)
- `VACINA_COV` — COVID vaccination (`'1'`=Yes)
- `SG_UF_NOT` — State code (e.g., `'SP'`, `'RJ'`)

### Visualization Tools

| Tool | Function | Description |
|------|----------|-------------|
| `generate_sars_charts` | `daily_data, monthly_data → str` | Generate 3 time-series charts |
| `generate_uf_chart` | `uf_data → str` | Generate state-level chart with filters |
| `calculate_statistics` | `monthly_data → str` | Trend analysis & growth rates |
| `calculate_rates_comparison` | `data_2024, data_2025 → str` | Year-over-year comparison |

### News Tools

| Tool | Function | Description |
|------|----------|-------------|
| `crew_search_news` | `query: str → str` | Search Brazilian health news via Tavily |

**Trusted Sources:**
- `gov.br`, `saude.gov.br`, `fiocruz.br`
- `g1.globo.com`, `folha.uol.com.br`, `estadao.com.br`
- `drauziovarella.uol.com.br`

## Project Structure

```
sars-reporting-agent/
├── .env                    # Environment variables
├── .python-version
├── pyproject.toml          # Project dependencies
├── uv.lock                 # Locked dependencies
├── README.md
│
├── data/
│   ├── raw/                # DATASUS CSV files
│   │   ├── INFLUD24-*.csv
│   │   └── INFLUD25-*.csv
│   └── sars.db             # DuckDB database
│
├── outputs/                    # Generated reports
│   └── YYYY-MM-DD_HH-MM-SS/
│       ├── relatorio_srag.md
│       ├── relatorio_srag.html
│       └── *.html (charts)
│
├── src/
│   ├── main.py             # Entry point
│   ├── config.py           # Settings & paths
│   ├── agents.py           # Agents & tasks
│   ├── ingest.py           # Data ingestion
│   │
│   ├── tools/
│   │   ├── database.py     # DuckDB query tool
│   │   ├── news.py         # Tavily search tool
│   │   ├── visualization.py # Plotly charts
│   │   └── html_converter.py # MD → HTML
│   │
│   └── templates/
│       └── report_template.html
│
└── notebooks/
    └── exploratory_analysis.ipynb
```

---

<p align="center">
  <sub>Data source: <a href="https://opendatasus.saude.gov.br/">OpenDATASUS</a> — Ministério da Saúde</sub>
</p>

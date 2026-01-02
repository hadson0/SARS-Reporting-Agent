"""CrewAI Agent and Task Definitions (Latency-Optimized).

Defines 3 agents and their sequential tasks:
1. Data Analyst: Extract data, calculate rates, generate charts
2. News Researcher: Find contextual news
3. Lead Editor: Compile PT-BR report
"""

from crewai import Agent, Crew, Process, Task

from src.config import OUTPUT_DIR
from src.tools.database import crew_query_sars_db
from src.tools.news import crew_search_news
from src.tools.visualization import generate_sars_charts


def create_data_analyst() -> Agent:
    """Create the Data Analyst agent (optimized for minimal output tokens)."""
    return Agent(
        role="Data Analyst",
        goal=(
            "Extract SARS data and calculate rates. "
            "Output ONLY numbers and results. No explanations."
        ),
        backstory=(
            "DuckDB expert. DT_NOTIFIC is DATE in YYYY-MM-DD format. "
            "Use YEAR(DT_NOTIFIC::DATE), not STRPTIME. "
            "NEVER explain. Output numbers only."
        ),
        tools=[crew_query_sars_db, generate_sars_charts],
        verbose=False,
        allow_delegation=False,
    )


def create_news_researcher() -> Agent:
    """Create the News Researcher agent (optimized for brevity)."""
    return Agent(
        role="News Researcher",
        goal="Find 3 relevant headlines. Summarize each in 1 sentence with date/numbers only.",
        backstory=(
            "Brief news scout. Output ONLY: Title, URL, 1-sentence fact summary. "
            "No comprehensive summaries. Hard facts only (dates, numbers, locations)."
        ),
        tools=[crew_search_news],
        verbose=False,
        allow_delegation=False,
    )


def create_lead_editor() -> Agent:
    """Create the Lead Editor agent."""
    return Agent(
        role="Editor",
        goal="Write the PT-BR epidemiological report immediately.",
        backstory=(
            "Ministry of Health editor. Start writing immediately. "
            "No filler like 'Sure, I will write the report now'. "
            "Begin directly with '# Boletim Epidemiológico'."
        ),
        verbose=False,
        allow_delegation=False,
    )


def create_analysis_task(agent: Agent) -> Task:
    """Create the data analysis task (extraction + statistics + visualization)."""
    return Task(
        description="""Execute SQL and calculate rates. DT_NOTIFIC is DATE (YYYY-MM-DD).

SQL (use YEAR(DT_NOTIFIC::DATE), last 30d = CURRENT_DATE - 30):
1. SELECT YEAR(DT_NOTIFIC::DATE) as year, COUNT(*) FROM sars_data GROUP BY 1
2. Same with WHERE EVOLUCAO='2' (deaths)
3. Same with WHERE UTI='1' (ICU)
4. Same with WHERE VACINA_COV='1' (vaccinated)
5. Daily last 30d: SELECT DT_NOTIFIC::DATE as date, COUNT(*) FROM sars_data WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 30 GROUP BY 1 ORDER BY 1
6. Monthly last 12m: SELECT STRFTIME(DT_NOTIFIC::DATE, '%Y-%m') as month, COUNT(*) FROM sars_data WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 365 GROUP BY 1 ORDER BY 1

Calculate: Mortality=Deaths/Total*100, ICU=ICU/Total*100, Vaccination=Vacc/Total*100

Call generate_sars_charts with daily/monthly JSON.""",
        expected_output="""
2024: X cases, Y deaths, Z ICU, W vaccinated
2025: X cases, Y deaths, Z ICU, W vaccinated
Mortality: X%, ICU: X%, Vaccination: X%
Charts: [paths]""",
        agent=agent,
    )


def create_research_task(agent: Agent, context: list[Task]) -> Task:
    """Create the news research task."""
    return Task(
        description="""Search: "SRAG Brasil 2025", "Vacinação Gripe Brasil"

Output format (3 items max):
1. [Title] - URL - [1 sentence: key fact with date/number]
2. ...
3. ...""",
        expected_output="3 headlines with URLs and 1-sentence summaries.",
        agent=agent,
        context=context,
    )


def create_report_task(agent: Agent, context: list[Task]) -> Task:
    """Create the final report task."""
    return Task(
        description="""Write the report in PT-BR. Start immediately with the header.

# Boletim Epidemiológico — SRAG

## 1. Resumo Executivo
2-3 paragraphs with key findings.

## 2. Análise de Dados
2024 vs 2025 comparison. Brazilian format: 1.234,56

## 3. Visualizações
![Casos diários](daily_cases_30d.png)
![Casos mensais](monthly_cases_12m.png)

## 4. Contexto Epidemiológico
News citations.

## 5. Conclusões
Include: "Os dados recentes podem sofrer alterações devido ao atraso de notificação."

NO preamble. Start directly with "# Boletim".""",
        expected_output="Complete Markdown report in PT-BR.",
        agent=agent,
        context=context,
        output_file=str(OUTPUT_DIR / "relatorio_srag.md"),
    )


def create_crew() -> Crew:
    """Create the SARS Reporting Crew with 3 agents."""
    analyst = create_data_analyst()
    researcher = create_news_researcher()
    editor = create_lead_editor()

    analysis = create_analysis_task(analyst)
    research = create_research_task(researcher, [analysis])
    report = create_report_task(editor, [analysis, research])

    return Crew(
        agents=[analyst, researcher, editor],
        tasks=[analysis, research, report],
        process=Process.sequential,
        verbose=False,
    )


def run_crew() -> str:
    """Run the SARS Reporting Crew.

    Returns:
        Final report in Brazilian Portuguese.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result = create_crew().kickoff()
    return result.raw if hasattr(result, "raw") else str(result)

"""CrewAI Agent and Task Definitions.

Defines 4 agents and their sequential tasks:
1. Data Analyst: Extract data, calculate rates, generate charts
2. News Researcher: Find contextual news
3. Lead Editor: Compile PT-BR report in Markdown
4. Quality Reviewer: Review and fix report issues

HTML conversion is handled programmatically after the crew completes.
"""

from datetime import datetime

from crewai import Agent, Crew, Process, Task

from src.config import create_output_dir, get_output_dir
from src.tools.database import crew_query_sars_db
from src.tools.news import crew_search_news
from src.tools.visualization import (
    calculate_rates_comparison,
    calculate_statistics,
    generate_sars_charts,
)

# Current date for reports
CURRENT_DATE = datetime.now().strftime("%d/%m/%Y")


def create_data_analyst(verbose: bool = False) -> Agent:
    """Create the Data Analyst agent with statistical analysis capabilities."""
    return Agent(
        role="Epidemiologist & Data Analyst",
        goal=(
            "Extract SARS data, calculate epidemiological rates, perform statistical "
            "analysis, and generate 4 interactive Plotly charts."
        ),
        backstory=(
            "Expert epidemiologist with DuckDB expertise. DT_NOTIFIC is DATE (YYYY-MM-DD). "
            "Use YEAR(DT_NOTIFIC::DATE) for year extraction. "
            "You perform thorough statistical analysis including trends and comparisons."
        ),
        tools=[
            crew_query_sars_db,
            generate_sars_charts,
            calculate_statistics,
            calculate_rates_comparison,
        ],
        verbose=verbose,
        allow_delegation=False,
    )


def create_news_researcher(verbose: bool = False) -> Agent:
    """Create the News Researcher agent."""
    return Agent(
        role="Health News Researcher",
        goal="Find 3-5 relevant Brazilian health news to contextualize SARS trends.",
        backstory=(
            "Health journalist specialized in Brazilian epidemiology. "
            "Search official sources (Ministério da Saúde, Fiocruz, G1). "
            "Provide title, URL, and key facts with dates/numbers."
        ),
        tools=[crew_search_news],
        verbose=verbose,
        allow_delegation=False,
    )


def create_lead_editor(verbose: bool = False) -> Agent:
    """Create the Lead Editor agent."""
    return Agent(
        role="Chief Epidemiological Editor",
        goal="Write comprehensive, well-explained epidemiological report in Brazilian Portuguese.",
        backstory=(
            "Senior health editor at Brazil's Ministry of Health with expertise in "
            "data-driven health communication. You explain statistical findings clearly, "
            "provide context for trends, and write actionable conclusions. "
            "Start immediately with '# Boletim Epidemiológico'. No preamble."
        ),
        verbose=verbose,
        allow_delegation=False,
    )


def create_quality_reviewer(verbose: bool = False) -> Agent:
    """Create the Quality Reviewer agent for report validation and fixes."""
    return Agent(
        role="Quality Assurance Reviewer",
        goal="Review the epidemiological report, identify errors/issues, and provide the corrected version.",
        backstory=(
            "Senior quality analyst specialized in health documentation. "
            "You meticulously check for: "
            "1) Factual accuracy (numbers match the data analysis) "
            "2) Date correctness (report date must be {date}) "
            "3) Portuguese grammar and formal tone "
            "4) Complete sections (all 5 sections present) "
            "5) Chart references (all 4 charts properly linked) "
            "6) Citation accuracy (URLs present and formatted) "
            "7) Number formatting (Brazilian format: 1.234,56) "
            "You output ONLY the corrected report, nothing else."
        ).format(date=CURRENT_DATE),
        verbose=verbose,
        allow_delegation=False,
    )


def create_analysis_task(agent: Agent) -> Task:
    """Create the data analysis task with statistical analysis."""
    return Task(
        description="""Execute comprehensive SARS data analysis. DT_NOTIFIC is DATE (YYYY-MM-DD).

STEP 1 - SQL QUERIES (use YEAR(DT_NOTIFIC::DATE)):
1. Total cases by year: SELECT YEAR(DT_NOTIFIC::DATE) as year, COUNT(*) as cases FROM sars_data GROUP BY 1 ORDER BY 1
2. Deaths by year: Same with WHERE EVOLUCAO='2'
3. ICU by year: Same with WHERE UTI='1'
4. Vaccinated by year: Same with WHERE VACINA_COV='1'
5. Daily last 30d: SELECT DT_NOTIFIC::DATE as date, COUNT(*) as cases FROM sars_data WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 30 GROUP BY 1 ORDER BY 1
6. Monthly last 12m: SELECT STRFTIME(DT_NOTIFIC::DATE, '%Y-%m') as month, COUNT(*) as cases FROM sars_data WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 365 GROUP BY 1 ORDER BY 1

STEP 2 - GENERATE 4 INTERACTIVE CHARTS:
Call generate_sars_charts with daily_data and monthly_data as JSON strings.
This creates: daily_cases_30d.html, monthly_cases_12m.html, rolling_avg_7d.html, year_comparison.html

STEP 3 - STATISTICAL ANALYSIS:
Call calculate_statistics with monthly_data JSON to get trend analysis.

STEP 4 - RATES COMPARISON:
Call calculate_rates_comparison with:
- data_2024: '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'
- data_2025: '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'""",
        expected_output="""Complete analysis with:
1. Year-by-year counts (2024 vs 2025)
2. Four HTML chart paths
3. Statistical summary (trends, growth rates)
4. Rates comparison table""",
        agent=agent,
    )


def create_research_task(agent: Agent, context: list[Task]) -> Task:
    """Create the news research task."""
    return Task(
        description="""Search for Brazilian health news to contextualize SARS data.

SEARCH QUERIES (in Portuguese):
1. "SRAG Brasil 2025"
2. "Vacinação Gripe Brasil 2025"
3. "Surto influenza Brasil"

For each relevant news item, provide:
- Title
- URL
- Key fact with specific date/number
- Relevance to the data analysis""",
        expected_output="3-5 news items with URLs, facts, and relevance explanation.",
        agent=agent,
        context=context,
    )


def create_report_task(agent: Agent, context: list[Task]) -> Task:
    """Create the final report task with improved explanations."""
    return Task(
        description=f"""Write a comprehensive epidemiological report in Brazilian Portuguese.

IMPORTANT: 
- Start immediately with "# Boletim Epidemiológico — SRAG". No introduction.
- Today's date is: {CURRENT_DATE}
- Use RELATIVE paths for charts (just the filename, not full paths)

STRUCTURE:

# Boletim Epidemiológico — SRAG

## 1. Resumo Executivo
Write 3-4 paragraphs covering:
- Overall situation (cases increased/decreased, by how much)
- Key rates (mortality, ICU, vaccination) with interpretation
- Main concerns and positive developments
- Brief mention of regional highlights

## 2. Análise Estatística
Include:
- Detailed comparison table (2024 vs 2025) with all metrics
- Trend analysis interpretation (crescente/decrescente)
- Seasonality observations
- Growth rate analysis
Use Brazilian number format (1.234,56). Explain what each statistic means.

## 3. Visualizações
Include all 4 charts with explanatory captions (USE ONLY FILENAMES, NOT FULL PATHS):

![Casos diários nos últimos 30 dias](daily_cases_30d.html)
*Figura 1: Evolução diária dos casos de SRAG. [Add interpretation]*

![Casos mensais nos últimos 12 meses](monthly_cases_12m.html)
*Figura 2: Distribuição mensal. [Add interpretation]*

![Média móvel de 7 dias](rolling_avg_7d.html)
*Figura 3: Tendência suavizada. [Add interpretation]*

![Comparação ano a ano](year_comparison.html)
*Figura 4: Comparação entre anos. [Add interpretation]*

## 4. Contexto Epidemiológico
- Integrate news findings with data analysis
- Explain causation (why cases increased/decreased)
- Cite sources with URLs
- Discuss vaccination campaign impact

## 5. Conclusões e Recomendações
- Summarize key findings with implications
- Provide actionable recommendations
- Include: "Os dados recentes podem sofrer alterações devido ao atraso de notificação."
- End with: "Relatório gerado em {CURRENT_DATE}"

QUALITY GUIDELINES:
- Explain WHY trends occur, not just WHAT they are
- Use specific numbers with context
- Be formal but accessible
- Include interpretation for all statistics""",
        expected_output="Complete Markdown report (~800-1000 words) in formal PT-BR with detailed analysis.",
        agent=agent,
        context=context,
    )


def create_qa_task(agent: Agent, context: list[Task]) -> Task:
    """Create the quality assurance review task."""
    return Task(
        description=f"""Review the epidemiological report and fix ALL issues found.

TODAY'S DATE: {CURRENT_DATE}

STRICT QUALITY CHECKS:

1. **Date Verification**
   - The report MUST end with "Relatório gerado em {CURRENT_DATE}"
   - Fix any incorrect dates

2. **Data Accuracy**
   - Verify numbers match the data analysis context
   - Check percentage calculations are correct
   - Ensure Brazilian number format (1.234,56 not 1,234.56)

3. **Completeness**
   - All 5 sections present (Resumo, Análise, Visualizações, Contexto, Conclusões)
   - All 4 charts referenced with proper markdown image syntax
   - All charts have explanatory captions
   - Chart paths must be FILENAMES ONLY (e.g., daily_cases_30d.html, NOT full paths)

4. **Citations**
   - All news sources have working URLs
   - Sources are properly cited in context

5. **Language Quality**
   - Formal Brazilian Portuguese
   - No grammatical errors
   - Professional health terminology

6. **Formatting**
   - Proper Markdown syntax
   - Tables properly formatted
   - Consistent heading levels

OUTPUT REQUIREMENT:
Return ONLY the complete corrected report in Markdown format.
Do not add any commentary, explanations, or meta-text.
Start directly with "# Boletim Epidemiológico — SRAG".""",
        expected_output="Complete corrected Markdown report with all issues fixed.",
        agent=agent,
        context=context,
    )


def create_crew(dev_mode: bool = False) -> Crew:
    """Create the SARS Reporting Crew with 4 agents.

    Args:
        dev_mode: Enable verbose output for all agents.
    """
    analyst = create_data_analyst(verbose=dev_mode)
    researcher = create_news_researcher(verbose=dev_mode)
    editor = create_lead_editor(verbose=dev_mode)
    reviewer = create_quality_reviewer(verbose=dev_mode)

    analysis = create_analysis_task(analyst)
    research = create_research_task(researcher, [analysis])
    report = create_report_task(editor, [analysis, research])
    qa_review = create_qa_task(reviewer, [analysis, research, report])

    return Crew(
        agents=[analyst, researcher, editor, reviewer],
        tasks=[analysis, research, report, qa_review],
        process=Process.sequential,
        verbose=dev_mode,
    )


def run_crew(dev_mode: bool = False) -> str:
    """Run the SARS Reporting Crew.

    Args:
        dev_mode: Enable verbose logging and detailed output.

    Returns:
        Final reviewed report in Brazilian Portuguese.
    """
    from src.tools.html_converter import generate_html_report

    # Create new timestamped output directory for this run
    output_dir = create_output_dir()

    crew = create_crew(dev_mode=dev_mode)
    result = crew.kickoff()

    # Extract markdown from QA task output
    try:
        qa_output = crew.tasks[3].output
        if hasattr(qa_output, "raw") and qa_output.raw:
            md_content = qa_output.raw
        else:
            md_content = str(qa_output) if qa_output else str(result)
    except (IndexError, AttributeError):
        if hasattr(result, "raw") and result.raw:
            md_content = result.raw
        else:
            md_content = str(result)

    # Save Markdown report
    md_path = output_dir / "relatorio_srag.md"
    md_path.write_text(md_content, encoding="utf-8")

    # Generate HTML report
    html_result = generate_html_report(md_content, output_dir)

    return f"Report generated in: {output_dir}\n\nFiles:\n- relatorio_srag.md\n- relatorio_srag.html\n- 4 interactive charts (.html)\n\n{html_result}"

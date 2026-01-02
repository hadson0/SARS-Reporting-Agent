"""Database Query Tool."""

import duckdb
from crewai.tools import tool

from src.config import DB_PATH


@tool
def crew_query_sars_db(query: str) -> str:
    """Execute SQL on DuckDB. Table: sars_data.

    Columns: DT_NOTIFIC (DATE, YYYY-MM-DD format), EVOLUCAO ('1'=Cure,'2'=Death),
    UTI ('1'=Yes), VACINA_COV ('1'=Yes), SG_UF_NOT (state code).

    DuckDB syntax examples:
    - Year: YEAR(DT_NOTIFIC::DATE)
    - Last 30 days: WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 30
    - Group by month: STRFTIME(DT_NOTIFIC::DATE, '%Y-%m')

    Args:
        query: SELECT query only.

    Returns:
        Query results or error.
    """
    if not DB_PATH.exists():
        return f"Error: Database not found at {DB_PATH}"

    if not query.strip().upper().startswith("SELECT"):
        return "Error: Only SELECT queries allowed."

    try:
        conn = duckdb.connect(str(DB_PATH), read_only=True)
        result = conn.execute(query).fetchdf()
        conn.close()
        return result.to_string(index=False) if not result.empty else "No results."
    except duckdb.Error as e:
        return f"DB error: {e}"

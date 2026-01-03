"""Read-only SQL query tool for SARS DuckDB database."""

import duckdb
import structlog
from crewai.tools import tool

from src.config import DB_PATH

log = structlog.get_logger()


@tool
def crew_query_sars_db(query: str) -> str:
    """Execute SELECT query on sars_data table.

    Key columns: DT_NOTIFIC (DATE), EVOLUCAO ('1'=Cure,'2'=Death),
    UTI ('1'=Yes), VACINA_COV ('1'=Yes), SG_UF_NOT (state code).

    DuckDB examples:
    - Year: YEAR(DT_NOTIFIC::DATE)
    - Last 30d: WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - 30
    - Monthly: STRFTIME(DT_NOTIFIC::DATE, '%Y-%m')
    """
    if not DB_PATH.exists():
        log.error("database_not_found", path=str(DB_PATH))
        return f"Error: Database not found at {DB_PATH}"

    if not query.strip().upper().startswith("SELECT"):
        log.warning("query_rejected_not_select", query=query[:100])
        return "Error: Only SELECT queries allowed."

    log.info("database_query_started", query=query[:200])

    try:
        conn = duckdb.connect(str(DB_PATH), read_only=True)
        result = conn.execute(query).fetchdf()
        conn.close()

        row_count = len(result)
        log.info("database_query_completed", row_count=row_count)

        return result.to_string(index=False) if not result.empty else "No results."

    except duckdb.ParserException as e:
        log.error("database_query_parse_error", error=str(e))
        return f"SQL parse error: {e}"
    except duckdb.CatalogException as e:
        log.error("database_query_catalog_error", error=str(e))
        return f"Table/column not found: {e}"
    except duckdb.Error as e:
        log.error("database_query_error", error=str(e), error_type=type(e).__name__)
        return f"DB error: {e}"

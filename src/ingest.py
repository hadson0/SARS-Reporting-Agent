"""Data ingestion for SARS data from DATASUS CSV files.

Usage: uv run python -m src.ingest
"""

from pathlib import Path

import duckdb
import structlog

from src.config import DATA_DIR, DB_PATH

log = structlog.get_logger()


def ingest_csv_files() -> None:
    """Read CSV files from data/raw/ and combine them into a single DuckDB table.

    Creates a sars_data table in data/sars.db containing all records
    from INFLUD24 and INFLUD25 CSV files.
    """
    raw_data_dir = DATA_DIR / "raw"

    csv_files = list(raw_data_dir.glob("INFLUD*.csv"))
    if not csv_files:
        log.error("no_csv_files_found", path=str(raw_data_dir))
        raise FileNotFoundError(f"No INFLUD*.csv files found in {raw_data_dir}")

    for csv_file in csv_files:
        if not csv_file.exists():
            log.error("csv_file_not_found", path=str(csv_file))
            raise FileNotFoundError(f"CSV file not found: {csv_file}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    log.info("ingestion_started", db_path=str(DB_PATH), num_files=len(csv_files))

    try:
        conn = duckdb.connect(str(DB_PATH))
        conn.execute("DROP TABLE IF EXISTS sars_data")
        log.info("dropped_existing_table", table="sars_data")

        csv_paths_str = ", ".join([f"'{csv}'" for csv in csv_files])
        create_table_query = f"""
            CREATE TABLE sars_data AS
            SELECT * FROM read_csv(
                [{csv_paths_str}],
                header=true,
                union_by_name=true,
                all_varchar=true
            )
        """
        conn.execute(create_table_query)
        log.info("table_created", table="sars_data")

        result = conn.execute("SELECT COUNT(*) FROM sars_data").fetchone()
        row_count = result[0] if result else 0

        columns_result = conn.execute(
            "SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'sars_data'"
        ).fetchone()
        column_count = columns_result[0] if columns_result else 0

        conn.close()

        log.info(
            "ingestion_completed",
            row_count=row_count,
            column_count=column_count,
            db_path=str(DB_PATH),
        )

    except duckdb.Error as e:
        log.error("ingestion_database_error", error=str(e), error_type=type(e).__name__)
        raise
    except (OSError, IOError) as e:
        log.error("ingestion_file_error", error=str(e), error_type=type(e).__name__)
        raise


if __name__ == "__main__":
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(colors=True),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(0),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
    ingest_csv_files()

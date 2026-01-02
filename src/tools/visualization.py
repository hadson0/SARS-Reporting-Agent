"""Visualization Tools.

This module provides tools for generating SARS data charts.
"""

import json

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from crewai.tools import tool as crewai_tool

from src.config import OUTPUT_DIR


@crewai_tool
def generate_sars_charts(daily_data: str, monthly_data: str) -> str:
    """Generate SARS visualization charts and save them to the outputs directory.

    This tool creates two PNG charts:
    1. daily_cases_30d.png: Line chart showing daily cases for the last 30 days.
    2. monthly_cases_12m.png: Bar chart showing monthly cases for the last 12 months.

    Args:
        daily_data: JSON string with daily case data. Expected format:
                   '[{"date": "2025-01-01", "cases": 150}, ...]'
                   Each entry must have 'date' (YYYY-MM-DD) and 'cases' (integer).
        monthly_data: JSON string with monthly case data. Expected format:
                     '[{"month": "2025-01", "cases": 4500}, ...]'
                     Each entry must have 'month' (YYYY-MM) and 'cases' (integer).

    Returns:
        A message confirming the chart paths or an error description.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    chart_paths = []

    try:
        # Parse and generate daily chart
        daily_records = json.loads(daily_data)
        daily_df = pd.DataFrame(daily_records)

        if not daily_df.empty and "date" in daily_df.columns and "cases" in daily_df.columns:
            daily_df["date"] = pd.to_datetime(daily_df["date"])
            daily_df = daily_df.sort_values("date")

            sns.set_theme(style="whitegrid", palette="muted")

            fig, ax = plt.subplots(figsize=(12, 5))
            sns.lineplot(
                data=daily_df,
                x="date",
                y="cases",
                marker="o",
                linewidth=2,
                markersize=6,
                color="#2563eb",
                ax=ax,
            )
            ax.set_title("Casos Diários de SRAG (Últimos 30 Dias)", fontsize=14, fontweight="bold")
            ax.set_xlabel("")
            ax.set_ylabel("Número de Casos", fontsize=11)
            ax.tick_params(axis="x", rotation=45)
            plt.tight_layout()

            daily_path = OUTPUT_DIR / "daily_cases_30d.png"
            plt.savefig(daily_path, dpi=150, bbox_inches="tight")
            plt.close(fig)
            chart_paths.append(str(daily_path))

        # Parse and generate monthly chart
        monthly_records = json.loads(monthly_data)
        monthly_df = pd.DataFrame(monthly_records)

        if not monthly_df.empty and "month" in monthly_df.columns and "cases" in monthly_df.columns:
            monthly_df["month"] = pd.to_datetime(monthly_df["month"] + "-01")
            monthly_df = monthly_df.sort_values("month")
            monthly_df["month_label"] = monthly_df["month"].dt.strftime("%b/%Y")

            fig, ax = plt.subplots(figsize=(12, 5))
            bars = ax.bar(
                monthly_df["month_label"],
                monthly_df["cases"],
                color="#10b981",
                edgecolor="#059669",
                linewidth=1.2,
            )

            for bar in bars:
                height = bar.get_height()
                ax.annotate(
                    f"{int(height):,}".replace(",", "."),
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                )

            ax.set_title("Casos Mensais de SRAG (Últimos 12 Meses)", fontsize=14, fontweight="bold")
            ax.set_xlabel("")
            ax.set_ylabel("Número de Casos", fontsize=11)
            ax.tick_params(axis="x", rotation=45)
            plt.tight_layout()

            monthly_path = OUTPUT_DIR / "monthly_cases_12m.png"
            plt.savefig(monthly_path, dpi=150, bbox_inches="tight")
            plt.close(fig)
            chart_paths.append(str(monthly_path))

        if chart_paths:
            return f"Charts generated successfully:\n- " + "\n- ".join(chart_paths)
        else:
            return "Error: Could not generate charts. Check that the data format is correct."

    except json.JSONDecodeError as e:
        return f"Error parsing JSON data: {e}"
    except Exception as e:
        return f"Error generating charts: {e}"


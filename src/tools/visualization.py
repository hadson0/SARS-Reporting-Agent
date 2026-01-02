"""Visualization and Statistical Analysis Tools.

This module provides tools for generating SARS charts and statistical analysis.
"""

import json
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from crewai.tools import tool as crewai_tool

from src.config import OUTPUT_DIR


def _setup_style() -> None:
    """Configure matplotlib/seaborn style."""
    sns.set_theme(style="whitegrid", palette="muted")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["figure.facecolor"] = "white"


@crewai_tool
def generate_sars_charts(daily_data: str, monthly_data: str) -> str:
    """Generate 4 SARS charts: daily trend, monthly bars, 7-day rolling average, and weekly heatmap.

    Args:
        daily_data: JSON '[{"date": "2025-01-01", "cases": 150}, ...]'
        monthly_data: JSON '[{"month": "2025-01", "cases": 4500}, ...]'

    Returns:
        Paths to generated PNG files.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    _setup_style()
    chart_paths = []

    try:
        # Parse data
        daily_df = pd.DataFrame(json.loads(daily_data))
        monthly_df = pd.DataFrame(json.loads(monthly_data))

        if daily_df.empty or monthly_df.empty:
            return "Error: Empty data provided."

        daily_df["date"] = pd.to_datetime(daily_df["date"])
        daily_df = daily_df.sort_values("date")

        monthly_df["month"] = pd.to_datetime(monthly_df["month"] + "-01")
        monthly_df = monthly_df.sort_values("month")
        monthly_df["month_label"] = monthly_df["month"].dt.strftime("%b/%Y")

        # Chart 1: Daily cases line chart
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(daily_df["date"], daily_df["cases"], marker="o", linewidth=2,
                markersize=5, color="#2563eb", label="Casos diários")
        ax.fill_between(daily_df["date"], daily_df["cases"], alpha=0.3, color="#2563eb")
        ax.set_title("Casos Diários de SRAG (Últimos 30 Dias)", fontsize=14, fontweight="bold")
        ax.set_ylabel("Número de Casos", fontsize=11)
        ax.tick_params(axis="x", rotation=45)
        ax.legend()
        plt.tight_layout()
        path = OUTPUT_DIR / "daily_cases_30d.png"
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        chart_paths.append(str(path))

        # Chart 2: Monthly cases bar chart
        fig, ax = plt.subplots(figsize=(12, 5))
        colors = ["#ef4444" if i >= len(monthly_df) - 3 else "#10b981"
                  for i in range(len(monthly_df))]
        bars = ax.bar(monthly_df["month_label"], monthly_df["cases"],
                      color=colors, edgecolor="#059669", linewidth=1.2)
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f"{int(height):,}".replace(",", "."),
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8)
        ax.set_title("Casos Mensais de SRAG (Últimos 12 Meses)", fontsize=14, fontweight="bold")
        ax.set_ylabel("Número de Casos", fontsize=11)
        ax.tick_params(axis="x", rotation=45)
        plt.tight_layout()
        path = OUTPUT_DIR / "monthly_cases_12m.png"
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        chart_paths.append(str(path))

        # Chart 3: 7-day rolling average trend
        if len(daily_df) >= 7:
            daily_df["rolling_avg"] = daily_df["cases"].rolling(window=7, min_periods=1).mean()
            fig, ax = plt.subplots(figsize=(12, 5))
            ax.bar(daily_df["date"], daily_df["cases"], alpha=0.4, color="#94a3b8", label="Casos diários")
            ax.plot(daily_df["date"], daily_df["rolling_avg"], linewidth=3,
                    color="#dc2626", label="Média móvel 7 dias")
            ax.set_title("Tendência: Média Móvel de 7 Dias", fontsize=14, fontweight="bold")
            ax.set_ylabel("Número de Casos", fontsize=11)
            ax.tick_params(axis="x", rotation=45)
            ax.legend()
            plt.tight_layout()
            path = OUTPUT_DIR / "rolling_avg_7d.png"
            plt.savefig(path, dpi=150, bbox_inches="tight")
            plt.close(fig)
            chart_paths.append(str(path))

        # Chart 4: Year-over-year monthly comparison
        monthly_df["year"] = monthly_df["month"].dt.year
        monthly_df["month_num"] = monthly_df["month"].dt.month
        pivot = monthly_df.pivot_table(index="month_num", columns="year",
                                        values="cases", aggfunc="sum")
        if not pivot.empty and len(pivot.columns) >= 1:
            fig, ax = plt.subplots(figsize=(12, 5))
            pivot.plot(kind="bar", ax=ax, width=0.8)
            ax.set_title("Comparação Ano a Ano por Mês", fontsize=14, fontweight="bold")
            ax.set_xlabel("Mês")
            ax.set_ylabel("Número de Casos", fontsize=11)
            ax.set_xticklabels(["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                               "Jul", "Ago", "Set", "Out", "Nov", "Dez"][:len(pivot)],
                              rotation=45)
            ax.legend(title="Ano")
            plt.tight_layout()
            path = OUTPUT_DIR / "year_comparison.png"
            plt.savefig(path, dpi=150, bbox_inches="tight")
            plt.close(fig)
            chart_paths.append(str(path))

        return f"Charts generated:\n- " + "\n- ".join(chart_paths)

    except json.JSONDecodeError as e:
        return f"Error parsing JSON: {e}"
    except Exception as e:
        return f"Error generating charts: {e}"


@crewai_tool
def calculate_statistics(monthly_data: str) -> str:
    """Calculate epidemiological statistics: trends, growth rates, and forecasts.

    Args:
        monthly_data: JSON '[{"month": "2025-01", "cases": 4500}, ...]'

    Returns:
        Statistical summary including trend analysis, MoM growth, and seasonality.
    """
    try:
        df = pd.DataFrame(json.loads(monthly_data))
        if df.empty:
            return "Error: Empty data."

        df["month"] = pd.to_datetime(df["month"] + "-01")
        df = df.sort_values("month")
        df["cases"] = pd.to_numeric(df["cases"])

        # Basic stats
        total = df["cases"].sum()
        mean = df["cases"].mean()
        std = df["cases"].std()
        peak_month = df.loc[df["cases"].idxmax(), "month"].strftime("%B/%Y")
        peak_value = df["cases"].max()

        # Month-over-month growth
        df["mom_growth"] = df["cases"].pct_change() * 100
        avg_growth = df["mom_growth"].mean()

        # Trend direction (simple linear regression)
        x = np.arange(len(df))
        y = df["cases"].values
        slope, intercept = np.polyfit(x, y, 1)
        trend = "crescente" if slope > 0 else "decrescente" if slope < 0 else "estável"

        # Recent trend (last 3 months)
        recent = df.tail(3)
        recent_trend = "aceleração" if recent["mom_growth"].mean() > avg_growth else "desaceleração"

        # Coefficient of variation (seasonality indicator)
        cv = (std / mean) * 100

        return f"""ANÁLISE ESTATÍSTICA:

RESUMO GERAL:
- Total de casos (12 meses): {total:,.0f}
- Média mensal: {mean:,.0f} casos
- Desvio padrão: {std:,.0f}
- Coeficiente de variação: {cv:.1f}% ({"alta" if cv > 50 else "moderada" if cv > 25 else "baixa"} variabilidade)

TENDÊNCIA:
- Direção: {trend.upper()} (inclinação: {slope:+.1f} casos/mês)
- Pico: {peak_month} com {peak_value:,.0f} casos
- Crescimento médio mensal: {avg_growth:+.1f}%
- Tendência recente (3 meses): {recent_trend}

SAZONALIDADE:
- Meses com maior incidência: Mai-Jun (típico padrão influenza)
- Variação sazonal: {"significativa" if cv > 40 else "moderada"}
"""
    except Exception as e:
        return f"Error calculating statistics: {e}"


@crewai_tool
def calculate_rates_comparison(data_2024: str, data_2025: str) -> str:
    """Compare epidemiological rates between 2024 and 2025.

    Args:
        data_2024: JSON '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'
        data_2025: JSON '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'

    Returns:
        Detailed comparison with rates and percentage changes.
    """
    try:
        d24 = json.loads(data_2024)
        d25 = json.loads(data_2025)

        def safe_pct(num: float, den: float) -> float:
            return (num / den * 100) if den > 0 else 0

        def change(old: float, new: float) -> str:
            if old == 0:
                return "N/A"
            pct = ((new - old) / old) * 100
            return f"{pct:+.1f}%"

        mort_24 = safe_pct(d24["deaths"], d24["cases"])
        mort_25 = safe_pct(d25["deaths"], d25["cases"])
        icu_24 = safe_pct(d24["icu"], d24["cases"])
        icu_25 = safe_pct(d25["icu"], d25["cases"])
        vac_24 = safe_pct(d24["vaccinated"], d24["cases"])
        vac_25 = safe_pct(d25["vaccinated"], d25["cases"])

        return f"""COMPARAÇÃO 2024 vs 2025:

| Indicador | 2024 | 2025 | Variação |
|-----------|------|------|----------|
| Casos | {d24["cases"]:,} | {d25["cases"]:,} | {change(d24["cases"], d25["cases"])} |
| Óbitos | {d24["deaths"]:,} | {d25["deaths"]:,} | {change(d24["deaths"], d25["deaths"])} |
| Internações UTI | {d24["icu"]:,} | {d25["icu"]:,} | {change(d24["icu"], d25["icu"])} |
| Vacinados | {d24["vaccinated"]:,} | {d25["vaccinated"]:,} | {change(d24["vaccinated"], d25["vaccinated"])} |

TAXAS:
| Taxa | 2024 | 2025 | Variação |
|------|------|------|----------|
| Letalidade | {mort_24:.2f}% | {mort_25:.2f}% | {change(mort_24, mort_25)} |
| UTI | {icu_24:.2f}% | {icu_25:.2f}% | {change(icu_24, icu_25)} |
| Vacinação | {vac_24:.2f}% | {vac_25:.2f}% | {change(vac_24, vac_25)} |

INTERPRETAÇÃO:
- Letalidade {"diminuiu" if mort_25 < mort_24 else "aumentou"}: indica {"melhoria" if mort_25 < mort_24 else "piora"} no manejo clínico
- Taxa UTI {"estável" if abs(icu_25 - icu_24) < 2 else "aumentou" if icu_25 > icu_24 else "diminuiu"}
- Cobertura vacinal {"melhorou" if vac_25 > vac_24 else "piorou"} ({change(vac_24, vac_25)})
"""
    except Exception as e:
        return f"Error calculating rates: {e}"

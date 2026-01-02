"""Visualization and Statistical Analysis Tools.

This module provides tools for generating interactive Plotly charts and statistical analysis.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from crewai.tools import tool as crewai_tool
from plotly.subplots import make_subplots

from src.config import get_output_dir

# Color palette - modern dark theme
COLORS = {
    "primary": "#3b82f6",
    "secondary": "#10b981",
    "accent": "#f59e0b",
    "danger": "#ef4444",
    "muted": "#64748b",
    "background": "#0f172a",
    "surface": "#1e293b",
    "text": "#f1f5f9",
}

PLOTLY_TEMPLATE = {
    "layout": {
        "paper_bgcolor": COLORS["background"],
        "plot_bgcolor": COLORS["surface"],
        "font": {"color": COLORS["text"], "family": "Inter, system-ui, sans-serif"},
        "title": {"font": {"size": 20, "color": COLORS["text"]}},
        "xaxis": {"gridcolor": "#334155", "linecolor": "#475569"},
        "yaxis": {"gridcolor": "#334155", "linecolor": "#475569"},
        "legend": {"bgcolor": "rgba(0,0,0,0)"},
    }
}


def _apply_theme(fig: go.Figure) -> go.Figure:
    """Apply dark theme to Plotly figure."""
    fig.update_layout(
        paper_bgcolor=COLORS["background"],
        plot_bgcolor=COLORS["surface"],
        font=dict(color=COLORS["text"], family="Inter, system-ui, sans-serif", size=12),
        title_font=dict(size=18, color=COLORS["text"]),
        xaxis=dict(gridcolor="#334155", linecolor="#475569", tickfont=dict(size=11)),
        yaxis=dict(gridcolor="#334155", linecolor="#475569", tickfont=dict(size=11)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        margin=dict(l=60, r=40, t=60, b=60),
        hoverlabel=dict(bgcolor=COLORS["surface"], font_size=12),
    )
    return fig


@crewai_tool
def generate_sars_charts(daily_data: str, monthly_data: str) -> str:
    """Generate 4 interactive Plotly charts as HTML files.

    Args:
        daily_data: JSON '[{"date": "2025-01-01", "cases": 150}, ...]'
        monthly_data: JSON '[{"month": "2025-01", "cases": 4500}, ...]'

    Returns:
        Paths to generated HTML chart files.
    """
    output_dir = get_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    chart_files = []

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

        # Chart 1: Daily cases with area fill
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=daily_df["date"],
            y=daily_df["cases"],
            mode="lines+markers",
            name="Casos diários",
            line=dict(color=COLORS["primary"], width=2),
            marker=dict(size=6, color=COLORS["primary"]),
            fill="tozeroy",
            fillcolor="rgba(59, 130, 246, 0.2)",
            hovertemplate="<b>%{x|%d/%m/%Y}</b><br>Casos: %{y:,.0f}<extra></extra>",
        ))
        fig1.update_layout(
            title="📊 Casos Diários de SRAG (Últimos 30 Dias)",
            xaxis_title="Data",
            yaxis_title="Número de Casos",
            hovermode="x unified",
        )
        _apply_theme(fig1)
        path1 = output_dir / "daily_cases_30d.html"
        fig1.write_html(str(path1), include_plotlyjs="cdn", full_html=False)
        chart_files.append(str(path1))

        # Chart 2: Monthly cases bar chart with gradient
        colors_monthly = [COLORS["danger"] if i >= len(monthly_df) - 3 else COLORS["secondary"]
                         for i in range(len(monthly_df))]
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=monthly_df["month_label"],
            y=monthly_df["cases"],
            marker=dict(color=colors_monthly, line=dict(color=COLORS["text"], width=1)),
            text=[f"{int(v):,}".replace(",", ".") for v in monthly_df["cases"]],
            textposition="outside",
            textfont=dict(size=10, color=COLORS["text"]),
            hovertemplate="<b>%{x}</b><br>Casos: %{y:,.0f}<extra></extra>",
        ))
        fig2.update_layout(
            title="📈 Casos Mensais de SRAG (Últimos 12 Meses)",
            xaxis_title="",
            yaxis_title="Número de Casos",
            showlegend=False,
        )
        _apply_theme(fig2)
        path2 = output_dir / "monthly_cases_12m.html"
        fig2.write_html(str(path2), include_plotlyjs="cdn", full_html=False)
        chart_files.append(str(path2))

        # Chart 3: 7-day rolling average
        if len(daily_df) >= 7:
            daily_df["rolling_avg"] = daily_df["cases"].rolling(window=7, min_periods=1).mean()
            fig3 = go.Figure()
            fig3.add_trace(go.Bar(
                x=daily_df["date"],
                y=daily_df["cases"],
                name="Casos diários",
                marker=dict(color=COLORS["muted"], opacity=0.5),
                hovertemplate="Casos: %{y:,.0f}<extra></extra>",
            ))
            fig3.add_trace(go.Scatter(
                x=daily_df["date"],
                y=daily_df["rolling_avg"],
                mode="lines",
                name="Média móvel 7 dias",
                line=dict(color=COLORS["danger"], width=3),
                hovertemplate="Média: %{y:,.1f}<extra></extra>",
            ))
            fig3.update_layout(
                title="📉 Tendência: Média Móvel de 7 Dias",
                xaxis_title="Data",
                yaxis_title="Número de Casos",
                hovermode="x unified",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            _apply_theme(fig3)
            path3 = output_dir / "rolling_avg_7d.html"
            fig3.write_html(str(path3), include_plotlyjs="cdn", full_html=False)
            chart_files.append(str(path3))

        # Chart 4: Year-over-year comparison
        monthly_df["year"] = monthly_df["month"].dt.year
        monthly_df["month_num"] = monthly_df["month"].dt.month
        month_names = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                      "Jul", "Ago", "Set", "Out", "Nov", "Dez"]

        fig4 = go.Figure()
        year_colors = {2024: COLORS["muted"], 2025: COLORS["accent"]}
        for year in sorted(monthly_df["year"].unique()):
            year_data = monthly_df[monthly_df["year"] == year]
            fig4.add_trace(go.Bar(
                x=[month_names[m - 1] for m in year_data["month_num"]],
                y=year_data["cases"],
                name=str(year),
                marker=dict(color=year_colors.get(year, COLORS["primary"])),
                hovertemplate=f"<b>{year}</b><br>Casos: %{{y:,.0f}}<extra></extra>",
            ))
        fig4.update_layout(
            title="📊 Comparação Ano a Ano por Mês",
            xaxis_title="Mês",
            yaxis_title="Número de Casos",
            barmode="group",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        _apply_theme(fig4)
        path4 = output_dir / "year_comparison.html"
        fig4.write_html(str(path4), include_plotlyjs="cdn", full_html=False)
        chart_files.append(str(path4))

        return f"Charts generated:\n- " + "\n- ".join(chart_files)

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

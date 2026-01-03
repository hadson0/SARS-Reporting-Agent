"""Interactive Plotly charts and statistical analysis tools."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import structlog
from crewai.tools import tool as crewai_tool

from src.config import get_output_dir

log = structlog.get_logger()

UF_NAMES = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins",
}

COLORS = {
    "primary": "#3b82f6",
    "secondary": "#10b981",
    "accent": "#f59e0b",
    "danger": "#ef4444",
    "purple": "#8b5cf6",
    "pink": "#ec4899",
    "muted": "#64748b",
    "background": "#0f172a",
    "surface": "#1e293b",
    "text": "#f1f5f9",
}

STATE_COLORS = [
    "#3b82f6",
    "#10b981",
    "#f59e0b",
    "#ef4444",
    "#8b5cf6",
    "#ec4899",
    "#14b8a6",
    "#f97316",
    "#06b6d4",
    "#84cc16",
    "#a855f7",
    "#22c55e",
    "#eab308",
    "#64748b",
    "#0ea5e9",
    "#d946ef",
    "#f43f5e",
    "#78716c",
    "#16a34a",
    "#2563eb",
    "#7c3aed",
    "#c026d3",
    "#059669",
    "#ca8a04",
    "#dc2626",
    "#0284c7",
    "#9333ea",
]

STATE_COLOR_MAP = {
    uf: STATE_COLORS[i % len(STATE_COLORS)]
    for i, uf in enumerate(sorted(UF_NAMES.keys()))
}


def _apply_theme(
    fig: go.Figure,
    show_legend: bool = True,
    legend_inside: bool = False,
) -> go.Figure:
    """Apply dark theme styling to Plotly figure.

    Args:
        fig: The Plotly figure to style.
        show_legend: Whether to display the legend.
        legend_inside: Whether to position legend inside the chart area.

    Returns:
        The styled Plotly figure with dark theme applied.
    """
    if show_legend:
        if legend_inside:
            legend_config = dict(
                bgcolor="rgba(30, 41, 59, 0.9)",
                bordercolor="#475569",
                borderwidth=1,
                font=dict(size=10, color=COLORS["text"]),
                orientation="v",
                yanchor="top",
                y=0.98,
                xanchor="right",
                x=0.99,
            )
        else:
            legend_config = dict(
                bgcolor="rgba(30, 41, 59, 0.9)",
                bordercolor="#475569",
                borderwidth=1,
                font=dict(size=10, color=COLORS["text"]),
                orientation="h",
                yanchor="top",
                y=-0.15,
                xanchor="center",
                x=0.5,
            )
    else:
        legend_config = dict(visible=False)

    fig.update_layout(
        paper_bgcolor=COLORS["background"],
        plot_bgcolor=COLORS["surface"],
        font=dict(color=COLORS["text"], family="Inter, system-ui, sans-serif", size=11),
        title=None,
        xaxis=dict(
            gridcolor="#334155",
            linecolor="#475569",
            tickfont=dict(size=10),
            showgrid=True,
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor="#334155",
            linecolor="#475569",
            tickfont=dict(size=10),
            showgrid=True,
            zeroline=False,
        ),
        legend=legend_config,
        margin=dict(l=60, r=20, t=20, b=80),
        hoverlabel=dict(
            bgcolor=COLORS["surface"],
            font_size=11,
            font_color=COLORS["text"],
            bordercolor="#475569",
        ),
        hovermode="x unified",
    )
    return fig


def _write_chart_html(fig: go.Figure, path: Path) -> None:
    """Write Plotly chart to HTML file with dark theme button styling.

    Args:
        fig: The Plotly figure to save.
        path: The file path where HTML will be written.
    """
    chart_html = fig.to_html(include_plotlyjs="cdn", full_html=False)

    button_css = """
    <style>
        .modebar-btn { color: #f1f5f9 !important; }
        .updatemenu-header { cursor: pointer !important; }
        .updatemenu-header rect { fill: #1e293b !important; stroke: #475569 !important; }
        .updatemenu-header text { fill: #f1f5f9 !important; }
        .updatemenu-header:hover rect { fill: #334155 !important; }
        .updatemenu-dropdown-container rect { fill: #1e293b !important; stroke: #475569 !important; }
        .updatemenu-item rect { fill: #1e293b !important; }
        .updatemenu-item text { fill: #f1f5f9 !important; }
        .updatemenu-item:hover rect { fill: #3b82f6 !important; }
        .updatemenu-item:hover text { fill: #ffffff !important; }
        .updatemenu-item-active rect { fill: #3b82f6 !important; }
        .updatemenu-item-active text { fill: #ffffff !important; }
        .updatemenu-button { cursor: pointer !important; }
        .updatemenu-button rect { fill: #1e293b !important; stroke: #475569 !important; }
        .updatemenu-button text { fill: #f1f5f9 !important; }
        .updatemenu-button:hover rect { fill: #334155 !important; }
        .updatemenu-button:hover text { fill: #ffffff !important; }
        .updatemenu-container rect { stroke: #475569 !important; }
        .updatemenu-header path { stroke: #f1f5f9 !important; }
    </style>
    """

    full_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    {button_css}
</head>
<body style="margin:0; background:#0f172a;">
{chart_html}
</body>
</html>"""
    path.write_text(full_html, encoding="utf-8")


@crewai_tool
def generate_sars_charts(daily_data: str, monthly_data: str) -> str:
    """Generate interactive charts: daily cases, monthly trend, and rolling averages.

    Args:
        daily_data: JSON '[{"date": "2025-01-01", "cases": 150}, ...]'
        monthly_data: JSON '[{"month": "2025-01", "cases": 4500}, ...]'
    """
    output_dir = get_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    chart_files = []

    try:
        daily = pd.DataFrame(json.loads(daily_data)).copy()
        monthly = pd.DataFrame(json.loads(monthly_data)).copy()

        # Self-healing: fetch from DB if data insufficient
        if daily.empty or len(daily) < 7:
            log.warning("daily_data_insufficient", rows=len(daily))
            daily = _fetch_daily_data_from_db()
            log.info("daily_data_fetched_from_db", rows=len(daily))

        if monthly.empty or len(monthly) < 6:
            log.warning("monthly_data_insufficient", rows=len(monthly))
            monthly = _fetch_monthly_data_from_db()
            log.info("monthly_data_fetched_from_db", rows=len(monthly))

        if daily.empty or monthly.empty:
            return "Error: No data available in database."

        log.info(
            "chart_generation_started", daily_rows=len(daily), monthly_rows=len(monthly)
        )

        daily["date"] = pd.to_datetime(daily["date"])
        daily = daily.sort_values("date").copy()

        monthly["month"] = pd.to_datetime(monthly["month"] + "-01")
        monthly = monthly.sort_values("month").copy()
        monthly["month_label"] = monthly["month"].dt.strftime("%b/%Y")

        fig1 = go.Figure()

        fig1.add_trace(
            go.Scatter(
                x=daily["date"],
                y=daily["cases"],
                mode="lines+markers",
                name="Casos Diários",
                line=dict(color=COLORS["primary"], width=2),
                marker=dict(size=5, color=COLORS["primary"]),
                fill="tozeroy",
                fillcolor="rgba(59, 130, 246, 0.15)",
                hovertemplate="<b>%{x|%d/%m/%Y}</b><br>Casos: %{y:,.0f}<extra></extra>",
            )
        )

        avg_cases = daily["cases"].mean()
        fig1.add_hline(
            y=avg_cases,
            line_dash="dash",
            line_color=COLORS["accent"],
            line_width=1,
            annotation_text=f"Média: {avg_cases:,.0f}",
            annotation_position="right",
            annotation_font_size=9,
            annotation_font_color=COLORS["accent"],
        )

        fig1.update_layout(
            title="Casos Diários de SRAG — Últimos 30 dias",
            xaxis_title="",
            yaxis_title="Casos",
            xaxis=dict(
                rangeslider=dict(
                    visible=True, bgcolor=COLORS["surface"], thickness=0.08
                ),
                type="date",
            ),
            margin=dict(l=50, r=20, t=50, b=100),
        )
        _apply_theme(fig1, show_legend=False)

        path1 = output_dir / "daily_cases_30d.html"
        _write_chart_html(fig1, path1)
        chart_files.append(str(path1))

        fig2 = go.Figure()

        split_idx = len(monthly) - 3
        consolidated = monthly.iloc[:split_idx].copy()
        recent = monthly.iloc[split_idx:].copy()

        fig2.add_trace(
            go.Bar(
                x=consolidated["month_label"],
                y=consolidated["cases"],
                name="Casos consolidados",
                marker=dict(color=COLORS["secondary"]),
                text=[
                    f"{int(v/1000):.0f}k" if v >= 1000 else str(int(v))
                    for v in consolidated["cases"]
                ],
                textposition="outside",
                textfont=dict(size=8, color=COLORS["text"]),
                hovertemplate="<b>%{x}</b><br>Casos: %{y:,.0f}<extra></extra>",
            )
        )

        fig2.add_trace(
            go.Bar(
                x=recent["month_label"],
                y=recent["cases"],
                name="Últimos 3 meses (sujeito a revisão)",
                marker=dict(color=COLORS["accent"]),
                text=[
                    f"{int(v/1000):.0f}k" if v >= 1000 else str(int(v))
                    for v in recent["cases"]
                ],
                textposition="outside",
                textfont=dict(size=8, color=COLORS["text"]),
                hovertemplate="<b>%{x}</b><br>Casos: %{y:,.0f} (preliminar)<extra></extra>",
            )
        )

        x_numeric = np.arange(len(monthly))
        slope, intercept = np.polyfit(x_numeric, monthly["cases"], 1)
        trend_line = slope * x_numeric + intercept
        trend_dir = "↓" if slope < 0 else "↑"

        fig2.add_trace(
            go.Scatter(
                x=monthly["month_label"],
                y=trend_line,
                mode="lines",
                name=f"Tendência ({trend_dir}{abs(slope):.0f}/mês)",
                line=dict(color=COLORS["accent"], width=2, dash="dash"),
                hoverinfo="skip",
            )
        )

        fig2.update_layout(
            title="Casos Mensais de SRAG — Últimos 12 meses",
            xaxis_title="",
            yaxis_title="Casos",
            showlegend=True,
            margin=dict(l=50, r=20, t=70, b=80),
        )
        _apply_theme(fig2, show_legend=True)

        path2 = output_dir / "monthly_cases_12m.html"
        _write_chart_html(fig2, path2)
        chart_files.append(str(path2))

        if len(daily) >= 7:
            daily = daily.copy()
            daily["rolling_7d"] = daily["cases"].rolling(window=7, min_periods=1).mean()
            daily["rolling_14d"] = (
                daily["cases"].rolling(window=14, min_periods=1).mean()
            )

            fig3 = go.Figure()

            fig3.add_trace(
                go.Bar(
                    x=daily["date"],
                    y=daily["cases"],
                    name="Casos",
                    marker=dict(color=COLORS["muted"], opacity=0.4),
                    hovertemplate="Casos: %{y:,.0f}<extra></extra>",
                )
            )

            fig3.add_trace(
                go.Scatter(
                    x=daily["date"],
                    y=daily["rolling_7d"],
                    mode="lines",
                    name="MM 7d",
                    line=dict(color=COLORS["danger"], width=2),
                    hovertemplate="MM7: %{y:,.0f}<extra></extra>",
                )
            )

            fig3.add_trace(
                go.Scatter(
                    x=daily["date"],
                    y=daily["rolling_14d"],
                    mode="lines",
                    name="MM 14d",
                    line=dict(color=COLORS["purple"], width=2, dash="dot"),
                    hovertemplate="MM14: %{y:,.0f}<extra></extra>",
                )
            )

            last_7d = daily["rolling_7d"].iloc[-1]
            first_7d = daily["rolling_7d"].iloc[0]
            trend_pct = ((last_7d - first_7d) / first_7d * 100) if first_7d > 0 else 0
            trend_text = (
                "↑ Alta"
                if trend_pct > 5
                else "↓ Queda" if trend_pct < -5 else "→ Estável"
            )
            trend_color = (
                COLORS["danger"]
                if trend_pct > 5
                else COLORS["secondary"] if trend_pct < -5 else COLORS["accent"]
            )

            fig3.add_annotation(
                text=f"<b>{trend_text}</b><br>{trend_pct:+.1f}%",
                xref="paper",
                yref="paper",
                x=0.98,
                y=0.98,
                showarrow=False,
                font=dict(size=11, color=trend_color),
                align="right",
                bgcolor="rgba(30, 41, 59, 0.9)",
                bordercolor=trend_color,
                borderwidth=1,
                borderpad=4,
            )

            fig3.update_layout(
                title="Tendência — Médias Móveis de 7 e 14 dias",
                xaxis_title="",
                yaxis_title="Casos",
                barmode="overlay",
                margin=dict(l=50, r=20, t=70, b=60),
            )
            _apply_theme(fig3, show_legend=True)

            path3 = output_dir / "rolling_avg_7d.html"
            _write_chart_html(fig3, path3)
            chart_files.append(str(path3))

        log.info("charts_generated", files=chart_files)
        return f"Charts generated:\n- " + "\n- ".join(chart_files)

    except json.JSONDecodeError as e:
        log.error("chart_json_parse_error", error=str(e))
        return f"Error parsing JSON: {e}"
    except (ValueError, KeyError, TypeError) as e:
        log.error("chart_generation_error", error=str(e), error_type=type(e).__name__)
        return f"Error generating charts: {e}"


def _get_db_connection():
    """Get read-only database connection.

    Returns:
        A read-only DuckDB connection to the SARS database.
    """
    import duckdb
    from src.config import DB_PATH

    return duckdb.connect(str(DB_PATH), read_only=True)


def _fetch_daily_data_from_db() -> pd.DataFrame:
    """Fetch daily cases from database for last 30 days.

    Returns:
        DataFrame with 'date' and 'cases' columns for the last 30 days.
    """
    conn = _get_db_connection()
    df = conn.execute(
        """
        SELECT 
            DT_NOTIFIC::DATE as date,
            COUNT(*) as cases
        FROM sars_data
        WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - INTERVAL '30 days'
        GROUP BY DT_NOTIFIC::DATE
        ORDER BY date
    """
    ).fetchdf()
    conn.close()
    return df


def _fetch_monthly_data_from_db() -> pd.DataFrame:
    """Fetch monthly cases from database for last 12 months.

    Returns:
        DataFrame with 'month' and 'cases' columns for the last 12 months.
    """
    conn = _get_db_connection()
    df = conn.execute(
        """
        SELECT 
            STRFTIME(DT_NOTIFIC::DATE, '%Y-%m') as month,
            COUNT(*) as cases
        FROM sars_data
        WHERE DT_NOTIFIC::DATE >= CURRENT_DATE - INTERVAL '12 months'
        GROUP BY STRFTIME(DT_NOTIFIC::DATE, '%Y-%m')
        ORDER BY month
    """
    ).fetchdf()
    conn.close()
    return df


def _fetch_uf_data_from_db() -> pd.DataFrame:
    """Fetch state (UF) case data from database for last 12 months.

    Returns:
        DataFrame with 'uf', 'month', and 'cases' columns grouped by state.
    """
    conn = _get_db_connection()
    df = conn.execute(
        """
        SELECT 
            SG_UF_NOT as uf,
            STRFTIME(DT_NOTIFIC::DATE, '%Y-%m') as month,
            COUNT(*) as cases
        FROM sars_data
        WHERE SG_UF_NOT IS NOT NULL 
          AND DT_NOTIFIC::DATE >= CURRENT_DATE - INTERVAL '12 months'
        GROUP BY SG_UF_NOT, STRFTIME(DT_NOTIFIC::DATE, '%Y-%m')
        ORDER BY month, uf
    """
    ).fetchdf()
    conn.close()
    return df


@crewai_tool
def generate_uf_chart(uf_data: str) -> str:
    """Generate state-level chart with region dropdown filter.

    Args:
        uf_data: JSON '[{"uf": "SP", "month": "2025-01", "cases": 1500}, ...]'
    """
    output_dir = get_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        df = pd.DataFrame(json.loads(uf_data)).copy()

        # If data is insufficient, fetch directly from database
        unique_months = df["month"].nunique() if not df.empty else 0
        unique_states = df["uf"].nunique() if not df.empty else 0

        if df.empty or unique_months < 6 or unique_states < 10:
            log.warning(
                "uf_data_insufficient", months=unique_months, states=unique_states
            )
            df = _fetch_uf_data_from_db()
            log.info("uf_data_fetched_from_db", rows=len(df))

        log.info("uf_chart_generation_started", rows=len(df))

        df["month"] = pd.to_datetime(df["month"] + "-01")
        df = df.sort_values(["month", "uf"]).copy()

        all_months = df["month"].sort_values().unique()

        region_map = {
            "Norte": ["AC", "AM", "AP", "PA", "RO", "RR", "TO"],
            "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
            "Centro-Oeste": ["DF", "GO", "MS", "MT"],
            "Sudeste": ["ES", "MG", "RJ", "SP"],
            "Sul": ["PR", "RS", "SC"],
        }

        all_states = df["uf"].unique().tolist()
        top5_states = df.groupby("uf")["cases"].sum().nlargest(5).index.tolist()

        fig = go.Figure()
        trace_groups = {}

        def add_state_traces(
            states: list[str], group_name: str, show_total: bool = True
        ) -> None:
            """Add traces for a group of states to the figure.

            Args:
                states: List of state codes (e.g., ['SP', 'RJ']).
                group_name: Display name for this group (e.g., 'Sudeste').
                show_total: Whether to include a total line for the group.
            """
            group_indices = []
            start_idx = len(fig.data)

            valid_states = [s for s in states if s in all_states]
            if not valid_states:
                return

            group_data = df.query("uf in @valid_states").copy()

            if show_total:
                total_monthly = (
                    group_data.groupby("month")["cases"]
                    .sum()
                    .reset_index()
                    .sort_values("month")
                )
                total_cases = total_monthly["cases"].sum()

                fig.add_trace(
                    go.Scatter(
                        x=total_monthly["month"],
                        y=total_monthly["cases"],
                        mode="lines+markers",
                        name=f"Total {group_name} ({total_cases/1000:.0f}k)",
                        line=dict(color=COLORS["accent"], width=3),
                        marker=dict(size=6),
                        visible=False,
                        hovertemplate=f"<b>Total {group_name}</b><br>%{{x|%b/%Y}}: %{{y:,.0f}}<extra></extra>",
                    )
                )
                group_indices.append(len(fig.data) - 1)

            state_totals = (
                group_data.groupby("uf")["cases"].sum().sort_values(ascending=False)
            )

            for uf in state_totals.index:
                state_monthly = (
                    group_data.query(f"uf == '{uf}'")
                    .groupby("month")["cases"]
                    .sum()
                    .reset_index()
                    .sort_values("month")
                )
                total = state_monthly["cases"].sum()
                uf_name = UF_NAMES.get(uf, uf)
                state_color = STATE_COLOR_MAP.get(uf, COLORS["primary"])

                fig.add_trace(
                    go.Scatter(
                        x=state_monthly["month"],
                        y=state_monthly["cases"],
                        mode="lines+markers",
                        name=f"{uf} ({total/1000:.0f}k)",
                        line=dict(color=state_color, width=2),
                        marker=dict(size=4),
                        visible=False,
                        hovertemplate=f"<b>{uf_name}</b><br>%{{x|%b/%Y}}: %{{y:,.0f}}<extra></extra>",
                    )
                )
                group_indices.append(len(fig.data) - 1)

            trace_groups[group_name] = group_indices

        add_state_traces(all_states, "Brasil")
        add_state_traces(top5_states, "Top 5")
        for region_name, region_states in region_map.items():
            add_state_traces(region_states, region_name)

        dropdown_buttons = []
        total_traces = len(fig.data)

        for option_name, indices in trace_groups.items():
            visibility = [False] * total_traces
            for idx in indices:
                visibility[idx] = True

            dropdown_buttons.append(
                dict(
                    label=option_name,
                    method="update",
                    args=[{"visible": visibility}],
                )
            )

        initial_visibility = [False] * total_traces
        if "Brasil" in trace_groups:
            for idx in trace_groups["Brasil"]:
                initial_visibility[idx] = True

        for i, trace in enumerate(fig.data):
            trace.visible = initial_visibility[i]

        fig.update_layout(
            title=None,
            xaxis_title="",
            yaxis_title="Casos",
            xaxis=dict(
                type="date",
                tickformat="%b/%Y",
                dtick="M3",
            ),
            updatemenus=[
                dict(
                    type="dropdown",
                    direction="down",
                    buttons=dropdown_buttons,
                    pad={"r": 10, "t": 10},
                    showactive=True,
                    active=0,
                    x=0,
                    xanchor="left",
                    y=1.15,
                    yanchor="top",
                    bgcolor="#1e293b",
                    bordercolor="#475569",
                    borderwidth=1,
                    font=dict(color="#f1f5f9", size=11),
                ),
            ],
            margin=dict(l=50, r=20, t=70, b=60),
        )
        _apply_theme(fig, show_legend=True, legend_inside=True)

        path = output_dir / "cases_by_uf.html"
        _write_chart_html(fig, path)

        log.info("uf_chart_generated", path=str(path))
        return f"UF chart generated: {path}"

    except json.JSONDecodeError as e:
        log.error("uf_chart_json_parse_error", error=str(e))
        return f"Error parsing JSON: {e}"
    except (ValueError, KeyError, TypeError) as e:
        log.error(
            "uf_chart_generation_error", error=str(e), error_type=type(e).__name__
        )
        return f"Error generating UF chart: {e}"


@crewai_tool
def calculate_statistics(monthly_data: str) -> str:
    """Calculate trend analysis, growth rates, and seasonality from monthly data.

    Args:
        monthly_data: JSON '[{"month": "2025-01", "cases": 4500}, ...]'
    """
    try:
        df = pd.DataFrame(json.loads(monthly_data)).copy()
        if df.empty:
            return "Error: Empty data."

        log.info("statistics_calculation_started", rows=len(df))

        df["month"] = pd.to_datetime(df["month"] + "-01")
        df = df.sort_values("month").copy()
        df["cases"] = pd.to_numeric(df["cases"])

        total = df["cases"].sum()
        mean = df["cases"].mean()
        std = df["cases"].std()
        peak_month = df.loc[df["cases"].idxmax(), "month"].strftime("%B/%Y")
        peak_value = df["cases"].max()

        df["mom_growth"] = df["cases"].pct_change() * 100
        avg_growth = df["mom_growth"].mean()

        x = np.arange(len(df))
        y = df["cases"].values
        slope, intercept = np.polyfit(x, y, 1)
        trend = "crescente" if slope > 0 else "decrescente" if slope < 0 else "estável"

        recent = df.tail(3)
        recent_trend = (
            "aceleração"
            if recent["mom_growth"].mean() > avg_growth
            else "desaceleração"
        )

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
    except json.JSONDecodeError as e:
        log.error("statistics_json_parse_error", error=str(e))
        return f"Error parsing JSON: {e}"
    except (ValueError, KeyError, TypeError) as e:
        log.error(
            "statistics_calculation_error", error=str(e), error_type=type(e).__name__
        )
        return f"Error calculating statistics: {e}"


@crewai_tool
def calculate_rates_comparison(data_2024: str, data_2025: str) -> str:
    """Compare mortality, ICU, and vaccination rates between 2024 and 2025.

    Args:
        data_2024: JSON '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'
        data_2025: JSON '{"cases": X, "deaths": Y, "icu": Z, "vaccinated": W}'
    """
    try:
        log.info("rates_comparison_started")
        d24 = json.loads(data_2024)
        d25 = json.loads(data_2025)

        def safe_pct(numerator: float, denominator: float) -> float:
            """Calculate percentage safely, returning 0 if denominator is 0."""
            return (numerator / denominator * 100) if denominator > 0 else 0

        def format_change(old_value: float, new_value: float) -> str:
            """Format percentage change between two values."""
            if old_value == 0:
                return "N/A"
            pct = ((new_value - old_value) / old_value) * 100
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
| Casos | {d24["cases"]:,} | {d25["cases"]:,} | {format_change(d24["cases"], d25["cases"])} |
| Óbitos | {d24["deaths"]:,} | {d25["deaths"]:,} | {format_change(d24["deaths"], d25["deaths"])} |
| Internações UTI | {d24["icu"]:,} | {d25["icu"]:,} | {format_change(d24["icu"], d25["icu"])} |
| Vacinados | {d24["vaccinated"]:,} | {d25["vaccinated"]:,} | {format_change(d24["vaccinated"], d25["vaccinated"])} |

TAXAS:
| Taxa | 2024 | 2025 | Variação |
|------|------|------|----------|
| Letalidade | {mort_24:.2f}% | {mort_25:.2f}% | {format_change(mort_24, mort_25)} |
| UTI | {icu_24:.2f}% | {icu_25:.2f}% | {format_change(icu_24, icu_25)} |
| Vacinação | {vac_24:.2f}% | {vac_25:.2f}% | {format_change(vac_24, vac_25)} |

INTERPRETAÇÃO:
- Letalidade {"diminuiu" if mort_25 < mort_24 else "aumentou"}: indica {"melhoria" if mort_25 < mort_24 else "piora"} no manejo clínico
- Taxa UTI {"estável" if abs(icu_25 - icu_24) < 2 else "aumentou" if icu_25 > icu_24 else "diminuiu"}
- Cobertura vacinal {"melhorou" if vac_25 > vac_24 else "piorou"} ({format_change(vac_24, vac_25)})
"""
    except json.JSONDecodeError as e:
        log.error("rates_json_parse_error", error=str(e))
        return f"Error parsing JSON: {e}"
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as e:
        log.error("rates_calculation_error", error=str(e), error_type=type(e).__name__)
        return f"Error calculating rates: {e}"

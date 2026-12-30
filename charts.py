"""Plotly chart builders with a consistent Dark FinTech theme for FinTrack."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from styles import CATEGORY_META

CHART_PALETTE = [
    "#3B82F6",
    "#8B5CF6",
    "#22D3EE",
    "#22C55E",
    "#F59E0B",
    "#EC4899",
    "#EF4444",
    "#94A3B8",
]


def _apply_dark_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent Dark FinTech styling to any Plotly figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#E2E8F0", size=12),
        margin=dict(l=16, r=16, t=24, b=16),
        legend=dict(
            bgcolor="rgba(17, 24, 39, 0.65)",
            bordercolor="rgba(148, 163, 184, 0.16)",
            borderwidth=1,
            font=dict(color="#CBD5E1", size=11),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#3B82F6",
            font=dict(color="#F8FAFC", size=12),
        ),
    )
    return fig


def create_category_donut(df: pd.DataFrame) -> go.Figure:
    """Build an interactive category-wise expense donut chart."""
    cat_df = df.groupby("category", as_index=False)["amount"].sum()
    cat_df = cat_df.sort_values("amount", ascending=False)

    color_map = {
        cat: CATEGORY_META.get(cat, {}).get("color", "#3B82F6")
        for cat in cat_df["category"]
    }

    fig = px.pie(
        cat_df,
        names="category",
        values="amount",
        hole=0.58,
        color="category",
        color_discrete_map=color_map,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(color="#FFFFFF", size=12),
        marker=dict(line=dict(color="#0B1120", width=2)),
        hovertemplate="<b>%{label}</b><br>Spent: ₹%{value:,.2f}<br>Share: %{percent}<extra></extra>",
    )
    fig.add_annotation(
        text=f"<b>₹{cat_df['amount'].sum():,.0f}</b><br><span style='font-size:11px;color:#94A3B8'>Total</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=16, color="#F8FAFC"),
    )
    return _apply_dark_layout(fig, height=360)


def create_monthly_bar(df: pd.DataFrame) -> go.Figure:
    """Build a monthly spending bar chart ordered chronologically."""
    monthly_df = (
        df.assign(month=df["date"].dt.strftime("%Y-%m"))
        .groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
    )

    fig = px.bar(
        monthly_df,
        x="month",
        y="amount",
        text=monthly_df["amount"].apply(lambda v: f"₹{v:,.0f}"),
    )
    fig.update_traces(
        marker=dict(
            color=monthly_df["amount"],
            colorscale=[[0, "#3B82F6"], [0.5, "#8B5CF6"], [1, "#22D3EE"]],
            line=dict(color="rgba(255,255,255,0.12)", width=1),
        ),
        textposition="outside",
        textfont=dict(color="#E2E8F0", size=11),
        hovertemplate="<b>Month: %{x}</b><br>Spending: ₹%{y:,.2f}<extra></extra>",
    )
    fig.update_xaxes(
        title="Month",
        type="category",
        showgrid=False,
        linecolor="rgba(148, 163, 184, 0.2)",
        tickfont=dict(color="#94A3B8"),
    )
    fig.update_yaxes(
        title="Amount (₹)",
        gridcolor="rgba(148, 163, 184, 0.12)",
        zerolinecolor="rgba(148, 163, 184, 0.2)",
        tickfont=dict(color="#94A3B8"),
    )
    return _apply_dark_layout(fig, height=360)


def create_monthly_trend_line(df: pd.DataFrame) -> go.Figure:
    """Build an interactive monthly expense trend line chart with area fill."""
    monthly_df = (
        df.assign(month=df["date"].dt.strftime("%Y-%m"))
        .groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
    )

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly_df["month"],
            y=monthly_df["amount"],
            mode="lines+markers",
            name="Monthly Spend",
            line=dict(color="#22D3EE", width=3, shape="spline"),
            marker=dict(
                size=9,
                color="#8B5CF6",
                line=dict(color="#F8FAFC", width=2),
            ),
            fill="tozeroy",
            fillcolor="rgba(34, 211, 238, 0.14)",
            hovertemplate="<b>%{x}</b><br>Total Spent: ₹%{y:,.2f}<extra></extra>",
        )
    )
    fig.update_xaxes(
        title="Month",
        type="category",
        showgrid=False,
        linecolor="rgba(148, 163, 184, 0.2)",
        tickfont=dict(color="#94A3B8"),
    )
    fig.update_yaxes(
        title="Amount (₹)",
        gridcolor="rgba(148, 163, 184, 0.12)",
        zerolinecolor="rgba(148, 163, 184, 0.2)",
        tickfont=dict(color="#94A3B8"),
    )
    return _apply_dark_layout(fig, height=360)


def create_budget_gauge(spent: float, budget: float) -> go.Figure:
    """Build an interactive budget utilization gauge chart."""
    if budget > 0:
        pct = (spent / budget) * 100.0
        axis_max = max(100.0, pct * 1.15)
    else:
        pct = 0.0
        axis_max = 100.0

    bar_color = "#22C55E"
    if pct >= 100:
        bar_color = "#EF4444"
    elif pct >= 80:
        bar_color = "#F59E0B"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=pct,
            number={"suffix": "%", "font": {"size": 34, "color": "#F8FAFC"}},
            delta={
                "reference": 100,
                "increasing": {"color": "#EF4444"},
                "decreasing": {"color": "#22C55E"},
                "suffix": "%",
            },
            title={
                "text": "Current Month Budget Utilization",
                "font": {"size": 14, "color": "#94A3B8"},
            },
            gauge={
                "axis": {
                    "range": [0, axis_max],
                    "tickcolor": "#94A3B8",
                    "tickfont": {"color": "#94A3B8", "size": 10},
                },
                "bar": {"color": bar_color, "thickness": 0.72},
                "bgcolor": "#0B1120",
                "borderwidth": 1,
                "bordercolor": "rgba(148, 163, 184, 0.22)",
                "steps": [
                    {"range": [0, 70], "color": "rgba(34, 197, 94, 0.14)"},
                    {"range": [70, 100], "color": "rgba(245, 158, 11, 0.14)"},
                    {"range": [100, axis_max], "color": "rgba(239, 68, 68, 0.14)"},
                ],
                "threshold": {
                    "line": {"color": "#22D3EE", "width": 3},
                    "thickness": 0.85,
                    "value": 100,
                },
            },
        )
    )
    return _apply_dark_layout(fig, height=360)

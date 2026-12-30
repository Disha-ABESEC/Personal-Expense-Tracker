"""Custom CSS and HTML helper components for FinTrack's Dark FinTech UI."""

import base64
from pathlib import Path
import streamlit as st

ASSETS_DIR = Path(__file__).parent / "assets"

CATEGORY_META = {
    "Food": {"icon": "🍔", "color": "#F59E0B", "bg": "rgba(245, 158, 11, 0.16)"},
    "Travel": {"icon": "✈️", "color": "#22D3EE", "bg": "rgba(34, 211, 238, 0.16)"},
    "Shopping": {"icon": "🛍️", "color": "#8B5CF6", "bg": "rgba(139, 92, 246, 0.16)"},
    "Education": {"icon": "📚", "color": "#3B82F6", "bg": "rgba(59, 130, 246, 0.16)"},
    "Entertainment": {"icon": "🎬", "color": "#EC4899", "bg": "rgba(236, 72, 153, 0.16)"},
    "Bills": {"icon": "🧾", "color": "#EF4444", "bg": "rgba(239, 68, 68, 0.16)"},
    "Health": {"icon": "🩺", "color": "#22C55E", "bg": "rgba(34, 197, 94, 0.16)"},
    "Other": {"icon": "📦", "color": "#94A3B8", "bg": "rgba(148, 163, 184, 0.16)"},
}

STANDARD_CATEGORIES = list(CATEGORY_META.keys())


def load_svg_data_uri(filename: str) -> str:
    """Return a base64 data URI for an SVG file in the assets directory."""
    svg_path = ASSETS_DIR / filename
    if not svg_path.exists():
        return ""
    encoded = base64.b64encode(svg_path.read_bytes()).decode("utf-8")
    return f"data:image/svg+xml;base64,{encoded}"


def format_category_label(category: str) -> str:
    """Return a category string prefixed with its icon."""
    meta = CATEGORY_META.get(category, CATEGORY_META["Other"])
    return f"{meta['icon']} {category}"


def inject_custom_css() -> None:
    """Inject FinTrack's Premium Dark FinTech CSS into the Streamlit app."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-main: #0B1120;
            --bg-secondary: #111827;
            --bg-card: #172033;
            --primary-blue: #3B82F6;
            --accent-purple: #8B5CF6;
            --accent-cyan: #22D3EE;
            --success-green: #22C55E;
            --warning-orange: #F59E0B;
            --text-main: #F8FAFC;
            --text-muted: #94A3B8;
            --border-subtle: rgba(148, 163, 184, 0.16);
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        /* Main App Background */
        .stApp {
            background:
                radial-gradient(circle at 12% 8%, rgba(59, 130, 246, 0.14), transparent 34%),
                radial-gradient(circle at 88% 14%, rgba(139, 92, 246, 0.14), transparent 36%),
                linear-gradient(160deg, #0B1120 0%, #111827 58%, #0B1120 100%);
            color: #F8FAFC;
        }

        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }

        /* Typography */
        h1, h2, h3, h4 {
            color: #F8FAFC !important;
            letter-spacing: -0.02em;
        }

        h1 {
            font-weight: 800 !important;
        }

        h2, h3 {
            font-weight: 700 !important;
        }

        p, label, span, .stMarkdown {
            color: #CBD5E1;
        }

        .ft-gradient-text {
            background: linear-gradient(90deg, #60A5FA 0%, #8B5CF6 55%, #22D3EE 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #111827 0%, #0F172A 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.15);
        }

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span {
            color: #E2E8F0;
        }

        /* Glassmorphism Cards */
        .ft-glass-card {
            background: linear-gradient(145deg, rgba(23, 32, 51, 0.92), rgba(17, 24, 39, 0.92));
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 18px;
            padding: 20px 22px;
            box-shadow: 0 12px 30px rgba(2, 6, 23, 0.35);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        }

        .ft-glass-card:hover {
            transform: translateY(-3px);
            border-color: rgba(59, 130, 246, 0.45);
            box-shadow: 0 16px 36px rgba(37, 99, 235, 0.16);
        }

        /* Custom Metric Card */
        .ft-metric-card {
            background: linear-gradient(145deg, rgba(23, 32, 51, 0.96), rgba(17, 24, 39, 0.94));
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 18px;
            padding: 18px 20px;
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.32);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
            position: relative;
            overflow: hidden;
            margin-bottom: 0.75rem;
        }

        .ft-metric-card::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: var(--accent-line, linear-gradient(90deg, #3B82F6, #8B5CF6));
        }

        .ft-metric-card:hover {
            transform: translateY(-4px);
            border-color: rgba(96, 165, 250, 0.45);
            box-shadow: 0 16px 34px rgba(59, 130, 246, 0.18);
        }

        .ft-metric-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 10px;
        }

        .ft-metric-label {
            color: #94A3B8;
            font-size: 0.84rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        .ft-metric-icon {
            width: 36px;
            height: 36px;
            border-radius: 10px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.1rem;
            background: rgba(59, 130, 246, 0.14);
            border: 1px solid rgba(59, 130, 246, 0.28);
        }

        .ft-metric-value {
            color: #F8FAFC;
            font-size: 1.65rem;
            font-weight: 800;
            line-height: 1.2;
            margin-bottom: 4px;
        }

        .ft-metric-sub {
            color: #94A3B8;
            font-size: 0.8rem;
        }

        /* Hero Banner */
        .ft-hero-banner {
            background: linear-gradient(135deg, rgba(23, 32, 51, 0.96) 0%, rgba(30, 41, 59, 0.92) 55%, rgba(49, 46, 129, 0.55) 100%);
            border: 1px solid rgba(96, 165, 250, 0.25);
            border-radius: 20px;
            padding: 22px 28px;
            box-shadow: 0 14px 36px rgba(2, 6, 23, 0.4);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 20px;
            margin-bottom: 1.2rem;
            flex-wrap: wrap;
        }

        .ft-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            color: #22D3EE;
            background: rgba(34, 211, 238, 0.12);
            border: 1px solid rgba(34, 211, 238, 0.28);
        }

        /* Streamlit Built-in Metrics Fallback */
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #172033, #111827);
            padding: 18px 20px;
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.16);
            box-shadow: 0 8px 22px rgba(2, 6, 23, 0.28);
            transition: transform 0.25s ease, border-color 0.25s ease;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: #3B82F6;
        }

        [data-testid="stMetricLabel"] {
            color: #94A3B8 !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
        }

        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-weight: 800 !important;
        }

        /* Buttons */
        .stButton > button,
        .stFormSubmitButton > button,
        .stDownloadButton > button {
            background: linear-gradient(90deg, #3B82F6 0%, #8B5CF6 100%);
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 12px;
            padding: 0.58rem 1.35rem;
            font-weight: 700;
            letter-spacing: 0.01em;
            box-shadow: 0 6px 18px rgba(59, 130, 246, 0.26);
            transition: all 0.22s ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover,
        .stDownloadButton > button:hover {
            background: linear-gradient(90deg, #2563EB 0%, #7C3AED 100%);
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(139, 92, 246, 0.35);
            border-color: rgba(34, 211, 238, 0.45);
        }

        .stButton > button:active,
        .stFormSubmitButton > button:active {
            transform: translateY(0px);
        }

        /* Input Fields */
        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTextArea textarea {
            background-color: #111827 !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 12px !important;
            padding: 0.55rem 0.85rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }

        .stTextInput input:focus,
        .stNumberInput input:focus,
        .stDateInput input:focus,
        .stTextArea textarea:focus {
            border-color: #3B82F6 !important;
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.25) !important;
        }

        .stSelectbox > div > div,
        .stMultiSelect > div > div {
            background-color: #111827 !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 12px !important;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: rgba(17, 24, 39, 0.85);
            padding: 8px;
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.14);
            margin-bottom: 1rem;
        }

        .stTabs [data-baseweb="tab"] {
            background-color: transparent;
            border-radius: 11px;
            padding: 10px 18px;
            color: #94A3B8;
            font-weight: 600;
            border: none;
            transition: all 0.2s ease;
        }

        .stTabs [data-baseweb="tab"]:hover {
            color: #F8FAFC;
            background: rgba(59, 130, 246, 0.12);
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, #3B82F6 0%, #8B5CF6 100%) !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
        }

        .stTabs [data-baseweb="tab-highlight"] {
            display: none;
        }

        /* Forms & Expanders */
        [data-testid="stForm"],
        [data-testid="stExpander"] {
            background: linear-gradient(145deg, rgba(23, 32, 51, 0.92), rgba(17, 24, 39, 0.92));
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 18px;
            padding: 18px;
            box-shadow: 0 10px 26px rgba(2, 6, 23, 0.28);
        }

        /* Dataframes */
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(2, 6, 23, 0.25);
        }

        /* Progress Bar */
        .stProgress > div > div > div {
            background: linear-gradient(90deg, #3B82F6 0%, #8B5CF6 50%, #22D3EE 100%);
            border-radius: 999px;
        }

        .stProgress > div > div {
            background-color: #0B1120;
            border-radius: 999px;
        }

        /* Alerts */
        [data-testid="stAlert"] {
            border-radius: 14px;
            border: 1px solid rgba(148, 163, 184, 0.2);
        }

        hr {
            border-color: rgba(148, 163, 184, 0.16);
        }

        /* Custom Styled HTML Table */
        .ft-table-wrap {
            overflow-x: auto;
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.16);
            background: #172033;
        }

        .ft-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.92rem;
        }

        .ft-table th {
            background: #111827;
            color: #94A3B8;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 0.76rem;
            letter-spacing: 0.05em;
            padding: 13px 16px;
            text-align: left;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        }

        .ft-table td {
            padding: 12px 16px;
            color: #F8FAFC;
            border-bottom: 1px solid rgba(148, 163, 184, 0.09);
        }

        .ft-table tr:last-child td {
            border-bottom: none;
        }

        .ft-table tr:hover td {
            background: rgba(59, 130, 246, 0.08);
        }

        .ft-cat-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(
    label: str,
    value: str,
    subtitle: str = "",
    icon: str = "💰",
    accent_gradient: str = "linear-gradient(90deg, #3B82F6, #8B5CF6)",
) -> None:
    """Render a glassmorphism FinTech KPI metric card."""
    st.markdown(
        f"""
        <div class="ft-metric-card" style="--accent-line: {accent_gradient};">
            <div class="ft-metric-top">
                <span class="ft-metric-label">{label}</span>
                <span class="ft-metric-icon">{icon}</span>
            </div>
            <div class="ft-metric-value">{value}</div>
            <div class="ft-metric-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "", icon: str = "") -> None:
    """Render a consistent FinTech section heading with optional subtitle."""
    prefix = f"{icon} " if icon else ""
    sub_html = (
        f'<p style="color:#94A3B8; margin:4px 0 0 0; font-size:0.95rem;">{subtitle}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div style="margin: 0.25rem 0 1rem 0;">
            <h2 style="margin:0; font-size:1.45rem;">{prefix}<span class="ft-gradient-text">{title}</span></h2>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

"""FinTrack – Personal Expense Tracker and Budget Dashboard."""

import html
import pandas as pd
import streamlit as st

from charts import (
    create_budget_gauge,
    create_category_donut,
    create_monthly_bar,
    create_monthly_trend_line,
)
from db import (
    add_expense,
    authenticate_user,
    delete_expense,
    get_connection,
    get_monthly_budget,
    get_monthly_spent,
    get_user_expenses,
    init_db,
    register_user,
    save_monthly_budget,
    update_expense,
)
from styles import (
    CATEGORY_META,
    STANDARD_CATEGORIES,
    format_category_label,
    inject_custom_css,
    load_svg_data_uri,
    render_metric_card,
    render_section_header,
)

st.set_page_config(
    page_title="FinTrack | Personal Expense Tracker",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

LOGO_URI = load_svg_data_uri("fintrack_logo.svg")
HERO_URI = load_svg_data_uri("hero_finance.svg")
EMPTY_URI = load_svg_data_uri("empty_state.svg")


def render_styled_transactions_table(df: pd.DataFrame, max_rows: int = 50) -> None:
    """Render a clean, FinTech-styled HTML transaction table."""
    display_df = df.head(max_rows).copy()
    rows_html = []

    for _, row in display_df.iterrows():
        cat = str(row["category"])
        meta = CATEGORY_META.get(cat, CATEGORY_META["Other"])
        desc = html.escape(str(row["description"] or "—"))
        date_str = str(row["date"])[:10]
        amount_str = f"₹{float(row['amount']):,.2f}"

        rows_html.append(
            f"<tr>"
            f"<td style='color:#94A3B8; font-weight:600;'>#{int(row['id'])}</td>"
            f"<td>{html.escape(date_str)}</td>"
            f"<td><span class='ft-cat-pill' style='background:{meta['bg']}; color:{meta['color']};'>"
            f"{meta['icon']} {html.escape(cat)}</span></td>"
            f"<td style='color:#CBD5E1;'>{desc}</td>"
            f"<td style='text-align:right; font-weight:700; color:#F8FAFC;'>{amount_str}</td>"
            f"</tr>"
        )

    table_html = f"""
    <div class="ft-table-wrap">
        <table class="ft-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Date</th>
                    <th>Category</th>
                    <th>Description</th>
                    <th style="text-align:right;">Amount</th>
                </tr>
            </thead>
            <tbody>
                {''.join(rows_html)}
            </tbody>
        </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)


def render_empty_state(title: str, message: str) -> None:
    """Render an attractive empty-state card with an illustration."""
    img_html = (
        f'<img src="{EMPTY_URI}" alt="Empty State" style="width:170px; margin-bottom:12px;" />'
        if EMPTY_URI
        else '<div style="font-size:2.5rem; margin-bottom:8px;">💳</div>'
    )
    st.markdown(
        f"""
        <div class="ft-glass-card" style="text-align:center; padding:34px 20px; margin-top:10px;">
            {img_html}
            <h3 style="margin:4px 0 8px 0; color:#F8FAFC;">{html.escape(title)}</h3>
            <p style="color:#94A3B8; max-width:480px; margin:0 auto; font-size:0.95rem;">
                {html.escape(message)}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_auth_page(conn) -> None:
    """Render the FinTrack Login & Registration landing page."""
    left_col, right_col = st.columns([1.15, 0.95], gap="large")

    with left_col:
        logo_img = (
            f'<img src="{LOGO_URI}" alt="FinTrack Logo" style="width:48px; height:48px;" />'
            if LOGO_URI
            else "💳"
        )
        hero_img = (
            f'<img src="{HERO_URI}" alt="FinTrack Analytics" '
            f'style="width:100%; max-width:490px; border-radius:18px; margin-top:16px;" />'
            if HERO_URI
            else ""
        )

        st.markdown(
            f"""
            <div style="padding: 8px 4px;">
                <div style="display:flex; align-items:center; gap:14px; margin-bottom:16px;">
                    {logo_img}
                    <div>
                        <div style="font-size:1.55rem; font-weight:800; color:#F8FAFC; line-height:1.1;">
                            Fin<span class="ft-gradient-text">Track</span>
                        </div>
                        <div style="font-size:0.78rem; color:#94A3B8; letter-spacing:0.06em; text-transform:uppercase;">
                            Personal Finance Suite
                        </div>
                    </div>
                </div>
                <h1 style="font-size:2.45rem !important; line-height:1.16; margin:0 0 12px 0;">
                    Smart Money Clarity,<br/>
                    <span class="ft-gradient-text">Built for Everyday Life.</span>
                </h1>
                <p style="font-size:1.05rem; color:#CBD5E1; margin-bottom:18px;">
                    Track Expenses. Manage Budgets. Build Better Financial Habits.
                </p>
                {hero_img}
                <div style="display:grid; grid-template-columns: repeat(3, 1fr); gap:12px; margin-top:18px;">
                    <div class="ft-glass-card" style="padding:14px;">
                        <div style="font-size:1.25rem;">📊</div>
                        <div style="font-weight:700; color:#F8FAFC; font-size:0.9rem; margin-top:4px;">Live Analytics</div>
                        <div style="color:#94A3B8; font-size:0.78rem;">Interactive spending charts</div>
                    </div>
                    <div class="ft-glass-card" style="padding:14px;">
                        <div style="font-size:1.25rem;">🎯</div>
                        <div style="font-weight:700; color:#F8FAFC; font-size:0.9rem; margin-top:4px;">Budget Guard</div>
                        <div style="color:#94A3B8; font-size:0.78rem;">Real-time monthly alerts</div>
                    </div>
                    <div class="ft-glass-card" style="padding:14px;">
                        <div style="font-size:1.25rem;">🔒</div>
                        <div style="font-weight:700; color:#F8FAFC; font-size:0.9rem; margin-top:4px;">Private Vault</div>
                        <div style="color:#94A3B8; font-size:0.78rem;">Isolated user data &amp; CSV</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right_col:
        st.markdown(
            """
            <div class="ft-glass-card" style="margin-bottom:14px;">
                <span class="ft-badge">✨ Welcome to FinTrack</span>
                <h2 style="margin:10px 0 4px 0; font-size:1.5rem;">Access Your Financial Workspace</h2>
                <p style="color:#94A3B8; margin:0; font-size:0.9rem;">
                    Sign in to view your dashboard or create a free personal account.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        login_tab, register_tab = st.tabs(["🔐 Sign In", "🚀 Create Account"])

        with login_tab:
            with st.form("login_form"):
                login_username = st.text_input(
                    "Username", placeholder="Enter your username"
                )
                login_password = st.text_input(
                    "Password", type="password", placeholder="Enter your password"
                )
                login_button = st.form_submit_button(
                    "Login to FinTrack", width="stretch"
                )

                if login_button:
                    user = authenticate_user(conn, login_username, login_password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.user_id = user[0]
                        st.session_state.username = user[1]
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

        with register_tab:
            with st.form("register_form"):
                new_username = st.text_input(
                    "Choose a Username", placeholder="e.g. alex_finance"
                )
                new_password = st.text_input(
                    "Create Password",
                    type="password",
                    placeholder="Minimum 8 characters",
                )
                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Re-enter your password",
                )
                register_button = st.form_submit_button(
                    "Create Account", width="stretch"
                )

                if register_button:
                    if new_password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        ok, msg = register_user(conn, new_username, new_password)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)


def render_sidebar(username: str, monthly_spent: float, monthly_budget: float) -> None:
    """Render FinTrack sidebar navigation summary and logout control."""
    with st.sidebar:
        logo_html = (
            f'<img src="{LOGO_URI}" alt="FinTrack" style="width:38px; height:38px;" />'
            if LOGO_URI
            else "💳"
        )
        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:12px; padding:6px 0 14px 0;">
                {logo_html}
                <div>
                    <div style="font-size:1.25rem; font-weight:800; color:#F8FAFC;">
                        Fin<span class="ft-gradient-text">Track</span>
                    </div>
                    <div style="font-size:0.74rem; color:#94A3B8;">Personal Finance</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="ft-glass-card" style="padding:14px 16px; margin-bottom:14px;">
                <div style="font-size:0.75rem; color:#94A3B8; text-transform:uppercase; letter-spacing:0.05em;">
                    Signed in as
                </div>
                <div style="font-size:1.05rem; font-weight:700; color:#F8FAFC; margin-top:3px;">
                    👤 {html.escape(username)}
                </div>
                <div style="margin-top:8px;">
                    <span class="ft-badge">● Active Session</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="ft-glass-card" style="padding:14px 16px; margin-bottom:16px;">
                <div style="font-size:0.78rem; color:#94A3B8; margin-bottom:6px;">This Month Snapshot</div>
                <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                    <span style="color:#CBD5E1; font-size:0.85rem;">Spent</span>
                    <span style="color:#22D3EE; font-weight:700; font-size:0.85rem;">₹{monthly_spent:,.2f}</span>
                </div>
                <div style="display:flex; justify-content:space-between;">
                    <span style="color:#CBD5E1; font-size:0.85rem;">Budget</span>
                    <span style="color:#F8FAFC; font-weight:700; font-size:0.85rem;">₹{monthly_budget:,.2f}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("🚪 Logout", width="stretch"):
            st.session_state.logged_in = False
            st.session_state.pop("user_id", None)
            st.session_state.pop("username", None)
            st.rerun()


def render_hero_header(username: str, current_month: str) -> None:
    """Render the top authenticated FinTrack welcome banner."""
    logo_html = (
        f'<img src="{LOGO_URI}" alt="FinTrack" style="width:52px; height:52px;" />'
        if LOGO_URI
        else "💳"
    )
    st.markdown(
        f"""
        <div class="ft-hero-banner">
            <div style="display:flex; align-items:center; gap:16px;">
                {logo_html}
                <div>
                    <span class="ft-badge">📅 {html.escape(current_month)} Overview</span>
                    <h1 style="margin:6px 0 2px 0; font-size:1.85rem !important;">
                        Welcome back, <span class="ft-gradient-text">{html.escape(username)}</span>
                    </h1>
                    <p style="margin:0; color:#94A3B8; font-size:0.92rem;">
                        Track Expenses. Manage Budgets. Build Better Financial Habits.
                    </p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard_tab(
    df: pd.DataFrame,
    current_month: str,
    monthly_budget: float,
    monthly_spent: float,
) -> None:
    """Render the Dashboard tab with 5 KPI cards, 4 Plotly charts, and recent transactions."""
    render_section_header(
        "Financial Overview",
        "Real-time analytics, monthly spending trends, and budget health.",
        "📊",
    )

    total_expenses = float(df["amount"].sum()) if not df.empty else 0.0
    total_tx = len(df)
    remaining_budget = monthly_budget - monthly_spent if monthly_budget > 0 else 0.0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_metric_card(
            "Total Expenses",
            f"₹{total_expenses:,.2f}",
            "All-time recorded spend",
            "💳",
            "linear-gradient(90deg, #3B82F6, #22D3EE)",
        )
    with c2:
        render_metric_card(
            "Current Month",
            f"₹{monthly_spent:,.2f}",
            f"Spending in {current_month}",
            "📅",
            "linear-gradient(90deg, #8B5CF6, #3B82F6)",
        )
    with c3:
        rem_accent = (
            "linear-gradient(90deg, #22C55E, #22D3EE)"
            if remaining_budget >= 0
            else "linear-gradient(90deg, #EF4444, #F59E0B)"
        )
        rem_sub = (
            "Available this month"
            if monthly_budget > 0 and remaining_budget >= 0
            else ("Over monthly budget" if monthly_budget > 0 else "No budget set yet")
        )
        render_metric_card(
            "Remaining Budget",
            f"₹{remaining_budget:,.2f}",
            rem_sub,
            "🛡️",
            rem_accent,
        )
    with c4:
        render_metric_card(
            "Transactions",
            f"{total_tx}",
            "Total expense entries",
            "🧾",
            "linear-gradient(90deg, #22D3EE, #3B82F6)",
        )
    with c5:
        render_metric_card(
            "Monthly Budget",
            f"₹{monthly_budget:,.2f}",
            f"Target for {current_month}",
            "🎯",
            "linear-gradient(90deg, #F59E0B, #8B5CF6)",
        )

    if df.empty:
        render_empty_state(
            "No Expenses Recorded Yet",
            "Head over to the Add Expense tab to record your first transaction and unlock interactive charts.",
        )
        return

    chart_df = df.copy()
    chart_df["date"] = pd.to_datetime(chart_df["date"], errors="coerce")
    chart_df = chart_df.dropna(subset=["date"])

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
    row1_left, row1_right = st.columns(2, gap="medium")

    with row1_left:
        st.markdown('<div class="ft-glass-card">', unsafe_allow_html=True)
        st.subheader("🍩 Category-wise Expense Breakdown")
        st.plotly_chart(create_category_donut(chart_df), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with row1_right:
        st.markdown('<div class="ft-glass-card">', unsafe_allow_html=True)
        st.subheader("📊 Monthly Spending Comparison")
        st.plotly_chart(create_monthly_bar(chart_df), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    row2_left, row2_right = st.columns(2, gap="medium")

    with row2_left:
        st.markdown('<div class="ft-glass-card">', unsafe_allow_html=True)
        st.subheader("📈 Monthly Expense Trend")
        st.plotly_chart(create_monthly_trend_line(chart_df), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with row2_right:
        st.markdown('<div class="ft-glass-card">', unsafe_allow_html=True)
        st.subheader("🎯 Budget Usage Visualization")
        st.plotly_chart(
            create_budget_gauge(monthly_spent, monthly_budget),
            width="stretch",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    render_section_header(
        "Recent Transactions",
        "Your latest 8 recorded expenses.",
        "🕒",
    )
    render_styled_transactions_table(df, max_rows=8)


def render_add_expense_tab(conn, user_id: int) -> None:
    """Render the Add Expense form with validation."""
    render_section_header(
        "Add New Expense",
        "Log a new transaction with category, date, amount, and notes.",
        "➕",
    )

    form_col, tip_col = st.columns([1.45, 0.75], gap="large")

    with form_col:
        with st.form("add_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                exp_date = st.date_input("Expense Date")
                amount = st.number_input(
                    "Amount (₹)",
                    min_value=1.0,
                    value=100.0,
                    step=10.0,
                    format="%.2f",
                )
            with c2:
                category = st.selectbox(
                    "Category",
                    STANDARD_CATEGORIES,
                    format_func=format_category_label,
                )
                description = st.text_input(
                    "Description",
                    placeholder="e.g. Lunch, Metro ticket, Textbooks",
                )

            submit = st.form_submit_button(
                "💾 Save Expense", width="stretch"
            )

            if submit:
                if amount <= 0:
                    st.error("Amount must be greater than ₹0.")
                else:
                    add_expense(
                        conn,
                        user_id,
                        str(exp_date),
                        category,
                        amount,
                        description or category,
                    )
                    st.success(
                        f"Added {format_category_label(category)} expense of ₹{amount:,.2f}!"
                    )
                    st.rerun()

    with tip_col:
        st.markdown(
            """
            <div class="ft-glass-card">
                <span class="ft-badge">💡 Smart Habit</span>
                <h3 style="margin:10px 0 8px 0;">Quick Logging Tips</h3>
                <ul style="color:#94A3B8; padding-left:18px; line-height:1.7; font-size:0.9rem;">
                    <li>Log expenses daily so monthly trends stay accurate.</li>
                    <li>Use clear descriptions to make CSV reports easy to audit.</li>
                    <li>Check the Budget tab after large purchases to stay on track.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_manage_expenses_tab(conn, df: pd.DataFrame, user_id: int) -> None:
    """Render the Manage Expenses page with table, edit, and confirmed delete."""
    render_section_header(
        "Manage Your Expenses",
        "Review, edit, or safely remove your recorded transactions.",
        "📝",
    )

    if df.empty:
        render_empty_state(
            "No Expenses to Manage",
            "Add your first expense in the Add Expense tab to edit or delete transactions here.",
        )
        return

    render_styled_transactions_table(df, max_rows=100)
    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    expense_labels = {
        int(row["id"]): (
            f"#{int(row['id'])} • {str(row['date'])[:10]} • "
            f"{format_category_label(str(row['category']))} • ₹{float(row['amount']):,.2f}"
            + (f" — {row['description']}" if row["description"] else "")
        )
        for _, row in df.iterrows()
    }

    selected_id = st.selectbox(
        "Select Transaction to Edit or Delete",
        options=list(expense_labels.keys()),
        format_func=lambda eid: expense_labels[eid],
    )

    selected = df[df["id"] == selected_id].iloc[0]

    edit_col, delete_col = st.columns([1.4, 0.8], gap="large")

    with edit_col:
        with st.expander("✏️ Edit Selected Expense", expanded=True):
            with st.form("edit_form"):
                c1, c2 = st.columns(2)
                with c1:
                    parsed_date = pd.to_datetime(
                        selected["date"], errors="coerce"
                    )
                    default_date = (
                        parsed_date.date()
                        if pd.notna(parsed_date)
                        else pd.Timestamp.today().date()
                    )
                    edit_date = st.date_input("Date", value=default_date)

                    edit_amount = st.number_input(
                        "Amount (₹)",
                        min_value=1.0,
                        value=max(1.0, float(selected["amount"])),
                        step=10.0,
                        format="%.2f",
                    )

                with c2:
                    categories = list(STANDARD_CATEGORIES)
                    current_cat = str(selected["category"])
                    if current_cat not in categories:
                        categories.append(current_cat)

                    edit_category = st.selectbox(
                        "Category",
                        categories,
                        index=categories.index(current_cat),
                        format_func=format_category_label,
                    )

                    edit_description = st.text_input(
                        "Description",
                        value=str(selected["description"] or ""),
                    )

                update_btn = st.form_submit_button(
                    "✅ Update Expense", width="stretch"
                )

                if update_btn:
                    updated = update_expense(
                        conn,
                        int(selected_id),
                        user_id,
                        str(edit_date),
                        edit_category,
                        edit_amount,
                        edit_description,
                    )
                    if updated:
                        st.success("Expense updated successfully!")
                        st.rerun()
                    else:
                        st.error("Could not update expense. Please try again.")

    with delete_col:
        st.markdown(
            f"""
            <div class="ft-glass-card" style="border-color: rgba(239, 68, 68, 0.32);">
                <span class="ft-badge" style="color:#FCA5A5; background:rgba(239,68,68,0.14); border-color:rgba(239,68,68,0.3);">
                    ⚠️ Danger Zone
                </span>
                <h3 style="margin:10px 0 6px 0;">Delete Transaction #{int(selected_id)}</h3>
                <p style="color:#94A3B8; font-size:0.88rem; margin-bottom:10px;">
                    Removing this expense permanently deletes it from your ledger.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        confirm_delete = st.checkbox(
            "Confirm permanent deletion",
            key=f"confirm_del_{selected_id}",
        )
        if st.button(
            "🗑️ Delete Selected Expense",
            disabled=not confirm_delete,
            width="stretch",
        ):
            deleted = delete_expense(conn, int(selected_id), user_id)
            if deleted:
                st.success("Expense deleted successfully!")
                st.rerun()
            else:
                st.error("Unable to delete expense.")


def render_budget_tab(conn, user_id: int, current_month: str) -> None:
    """Render the Monthly Budget Management tab."""
    render_section_header(
        "Monthly Budget Management",
        f"Set your spending limit for {current_month} and monitor utilization.",
        "💰",
    )

    saved_budget = get_monthly_budget(conn, current_month, user_id)
    default_budget = saved_budget if saved_budget is not None else 10000.0

    form_col, status_col = st.columns([0.95, 1.35], gap="large")

    with form_col:
        with st.form("budget_form"):
            new_budget = st.number_input(
                "Set Monthly Budget (₹)",
                min_value=1.0,
                value=float(default_budget),
                step=500.0,
                format="%.2f",
            )
            save = st.form_submit_button("💾 Save Budget", width="stretch")

            if save:
                save_monthly_budget(conn, current_month, new_budget, user_id)
                st.success(f"Monthly budget for {current_month} saved!")
                st.rerun()

    with status_col:
        if saved_budget is None:
            st.info(
                f"No budget saved for {current_month} yet. Set a target on the left to start tracking!"
            )
            return

        spent = get_monthly_spent(conn, current_month, user_id)
        remaining = saved_budget - spent
        pct_used = (spent / saved_budget) * 100.0 if saved_budget > 0 else 0.0

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            render_metric_card(
                "Budget",
                f"₹{saved_budget:,.2f}",
                current_month,
                "🎯",
            )
        with m2:
            render_metric_card(
                "Spent",
                f"₹{spent:,.2f}",
                "Month-to-date",
                "💸",
                "linear-gradient(90deg, #8B5CF6, #3B82F6)",
            )
        with m3:
            render_metric_card(
                "Remaining",
                f"₹{remaining:,.2f}",
                "Left to spend" if remaining >= 0 else "Exceeded",
                "🛡️",
                "linear-gradient(90deg, #22C55E, #22D3EE)"
                if remaining >= 0
                else "linear-gradient(90deg, #EF4444, #F59E0B)",
            )
        with m4:
            render_metric_card(
                "Utilization",
                f"{pct_used:.1f}%",
                "Of monthly limit",
                "📊",
                "linear-gradient(90deg, #22D3EE, #8B5CF6)",
            )

        progress_ratio = min(max(spent / saved_budget, 0.0), 1.0) if saved_budget > 0 else 0.0
        st.progress(progress_ratio)

        if remaining < 0:
            st.error(
                f"⚠️ Budget exceeded by ₹{abs(remaining):,.2f} ({pct_used:.1f}% used)."
            )
        elif pct_used >= 80:
            st.warning(
                f"⚡ Caution: You have used {pct_used:.1f}% of your monthly budget. ₹{remaining:,.2f} remaining."
            )
        else:
            st.success(
                f"✅ Great job! You are within your budget ({pct_used:.1f}% used, ₹{remaining:,.2f} remaining)."
            )


def render_reports_tab(df: pd.DataFrame) -> None:
    """Render the Expense Reports tab with category filtering and CSV download."""
    render_section_header(
        "Expense Reports & Export",
        "Filter transactions by category and export clean CSV reports.",
        "📥",
    )

    if df.empty:
        render_empty_state(
            "No Reports Available",
            "Once you record expenses, you can filter them by category and download CSV reports here.",
        )
        return

    categories = ["All"] + sorted(df["category"].dropna().unique().tolist())

    filter_col, _ = st.columns([1, 1.5])
    with filter_col:
        selected_category = st.selectbox(
            "Filter by Category",
            categories,
            format_func=lambda c: "🌐 All Categories" if c == "All" else format_category_label(c),
        )

    filtered_df = (
        df.copy()
        if selected_category == "All"
        else df[df["category"] == selected_category].copy()
    )

    total_filtered = float(filtered_df["amount"].sum()) if not filtered_df.empty else 0.0
    avg_filtered = float(filtered_df["amount"].mean()) if not filtered_df.empty else 0.0

    r1, r2, r3 = st.columns(3)
    with r1:
        render_metric_card(
            "Filtered Total",
            f"₹{total_filtered:,.2f}",
            f"Category: {selected_category}",
            "💰",
        )
    with r2:
        render_metric_card(
            "Matching Records",
            f"{len(filtered_df)}",
            "Transactions included",
            "🧾",
            "linear-gradient(90deg, #22D3EE, #3B82F6)",
        )
    with r3:
        render_metric_card(
            "Average Expense",
            f"₹{avg_filtered:,.2f}",
            "Per transaction",
            "📐",
            "linear-gradient(90deg, #8B5CF6, #22D3EE)",
        )

    render_styled_transactions_table(filtered_df, max_rows=200)
    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    export_df = filtered_df[["id", "date", "category", "amount", "description", "user_id"]]
    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download CSV Report",
        data=csv_data,
        file_name="Personal_Expense_Report.csv",
        mime="text/csv",
    )


def main() -> None:
    conn = get_connection()
    try:
        init_db(conn)

        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False

        if not st.session_state.logged_in:
            render_auth_page(conn)
            return

        user_id = st.session_state.user_id
        username = st.session_state.username
        current_month = pd.Timestamp.today().strftime("%Y-%m")

        df = get_user_expenses(conn, user_id)
        saved_budget = get_monthly_budget(conn, current_month, user_id)
        monthly_budget = saved_budget if saved_budget is not None else 0.0
        monthly_spent = get_monthly_spent(conn, current_month, user_id)

        render_sidebar(username, monthly_spent, monthly_budget)
        render_hero_header(username, current_month)

        dashboard_tab, add_tab, manage_tab, budget_tab, reports_tab = st.tabs(
            [
                "📊 Dashboard",
                "➕ Add Expense",
                "📝 Manage Expenses",
                "💰 Budget",
                "📥 Reports",
            ]
        )

        with dashboard_tab:
            render_dashboard_tab(df, current_month, monthly_budget, monthly_spent)

        with add_tab:
            render_add_expense_tab(conn, user_id)

        with manage_tab:
            render_manage_expenses_tab(conn, df, user_id)

        with budget_tab:
            render_budget_tab(conn, user_id, current_month)

        with reports_tab:
            render_reports_tab(df)
    finally:
        conn.close()


if __name__ == "__main__":
    main()

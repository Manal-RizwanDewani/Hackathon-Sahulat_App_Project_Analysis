from __future__ import annotations

import io
from html import escape as html_escape
import re
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Sahulat Insights | FemHack 2026",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="expanded",
)

BG = "#F6F5EF"
SURFACE = "#FFFFFF"
INK = "#252B28"
MUTED = "#737A75"
EMERALD = "#126B52"
EMERALD_DARK = "#0B4D3B"
MINT = "#91BDA8"
PALE_MINT = "#E8F1EB"
GOLD = "#C69A4B"
CORAL = "#C96E5D"
SLATE = "#7D8580"
GRID = "#E7E8E1"

STATUS_COLORS = {
    "Completed": EMERALD,
    "In Progress": MINT,
    "Pending": GOLD,
    "Cancelled": CORAL,
    "No-Show": SLATE,
}
CHANNEL_COLORS = {
    "App": EMERALD,
    "Web": GOLD,
    "AI Assistant": "#77A78E",
    "Unknown": SLATE,
}
METHOD_COLORS = [EMERALD, "#4D8D70", "#77A78E", GOLD, "#A96C51", SLATE, "#BBC5BD"]

REQUIRED = {
    "Bookings": [
        "booking_id", "customer_id", "provider_id", "service_id", "area",
        "booked_at", "scheduled_for", "status", "quoted_price_pkr", "channel",
    ],
    "Customers": [
        "customer_id", "full_name", "gender", "email", "phone", "area",
        "city", "signup_date", "preferred_language",
    ],
    "Payments": [
        "payment_id", "booking_id", "method", "amount_pkr", "paid_at",
        "is_flagged_fraud",
    ],
}


st.html(
    f"""
    <style>
      :root {{ color-scheme: light; }}
      .stApp {{ background: {BG}; color: {INK}; font-family: "Aptos", "Segoe UI", sans-serif; }}
      [data-testid="stHeader"] {{ background: rgba(246,245,239,.88); }}
      [data-testid="stSidebar"] {{ background: #EEECE4; border-right: 1px solid #E2E0D7; }}
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ color: #39423D; }}
      [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label {{ background: #F8F7F2; border: 1px solid #E1E5DD; border-radius: 12px; padding: 8px 12px; margin: 4px 0; transition: all .15s ease; }}
      [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {{ background: #E4F0E8; border-color: {EMERALD}; box-shadow: 0 2px 8px rgba(18,107,82,.10); color: {EMERALD_DARK}; font-weight: 650; }}
      [data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"] {{ accent-color: {EMERALD}; }}
      h1, h2, h3 {{ color: {INK}; letter-spacing: -.025em; }}
      h1 {{ font-size: clamp(2rem, 3vw, 2.7rem) !important; font-weight: 720 !important; }}
      h2 {{ font-size: 1.45rem !important; font-weight: 680 !important; margin-top: .6rem !important; }}
      h3 {{ font-size: 1.06rem !important; font-weight: 650 !important; }}
      [data-testid="stMetric"] {{ background: {SURFACE}; border: 1px solid #E8E9E2; border-radius: 16px; padding: 17px 19px; box-shadow: 0 3px 12px rgba(34,48,40,.035); }}
      [data-testid="stMetricLabel"] {{ color: {MUTED}; font-size: .82rem; }}
      [data-testid="stMetricValue"] {{ color: {EMERALD_DARK}; font-weight: 720; }}
      [data-testid="stMetricDelta"] {{ font-size: .76rem; }}
      .hero {{ background: linear-gradient(112deg, {EMERALD_DARK}, {EMERALD}); color: #F8F7F1; border-radius: 22px; padding: 28px 32px; margin: 4px 0 22px 0; box-shadow: 0 12px 28px rgba(11,77,59,.12); }}
      .hero h1 {{ color: #FBFAF5 !important; margin: 4px 0 4px 0 !important; }}
      .hero p {{ color: #DDEBE2; margin: 0; font-size: 1rem; }}
      .eyebrow {{ text-transform: uppercase; letter-spacing: .13em; font-size: .72rem; font-weight: 700; color: #BBD7C6; }}
      .section-kicker {{ color: {EMERALD}; text-transform: uppercase; letter-spacing: .11em; font-weight: 700; font-size: .72rem; margin: .2rem 0 .35rem 0; }}
      .insight {{ border-left: 3px solid {EMERALD}; background: {PALE_MINT}; padding: 14px 17px; border-radius: 0 12px 12px 0; color: #34443B; margin: 8px 0 16px 0; }}
      .quiet {{ color: {MUTED}; font-size: .88rem; }}
      div.stButton > button, div.stDownloadButton > button {{ background: {EMERALD}; color: white; border: 0; border-radius: 10px; font-weight: 650; }}
      div.stButton > button:hover, div.stDownloadButton > button:hover {{ background: {EMERALD_DARK}; color: white; border: 0; }}
      [data-testid="stFileUploader"] section {{ border-color: #C8D8CC; background: rgba(255,255,255,.72); }}
      [data-testid="stDataFrame"] {{ border: 1px solid #E5E6DF; border-radius: 12px; overflow: hidden; }}
      [data-testid="stAlert"] {{ border-radius: 12px; }}
      hr {{ border-color: #E1E3DC; }}
    </style>
    """,
)


def _read_csv(payload: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(payload), dtype="string", encoding="utf-8-sig", low_memory=False)


def _require_columns(frame: pd.DataFrame, name: str) -> None:
    missing = [column for column in REQUIRED[name] if column not in frame.columns]
    if missing:
        raise ValueError(f"{name} CSV is missing required columns: {', '.join(missing)}")


def _text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})


def _area_label(value: Any) -> Any:
    if pd.isna(value):
        return pd.NA
    value = re.sub(r"\s+", " ", str(value).strip()).title()
    value = value.replace("Dha", "DHA").replace("Gulistan E Johar", "Gulistan-e-Johar")
    value = value.replace("Gulshan E Iqbal", "Gulshan-e-Iqbal")
    value = value.replace("-E-", "-e-")
    aliases = {"Pechs": "PECHS", "Fb Area": "FB Area"}
    return aliases.get(value, value)


def _parse_mixed_dates(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, format="mixed", dayfirst=True, errors="coerce")


def _clean_bookings(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    _require_columns(raw, "Bookings")
    clean = raw.copy()
    exact_duplicates = int(clean.duplicated().sum())
    duplicate_ids = int(clean["booking_id"].duplicated().sum())
    input_missing = int(clean.isna().sum().sum())
    price_missing = int(clean["quoted_price_pkr"].isna().sum())

    for column in ["booking_id", "customer_id", "provider_id", "service_id", "area", "status", "channel"]:
        clean[column] = _text(clean[column])
    clean["status"] = clean["status"].str.title().replace({"No-Show": "No-Show", "Noshow": "No-Show"})
    clean["channel"] = clean["channel"].str.title().replace({"Ai Assistant": "AI Assistant"})
    clean["area"] = clean["area"].map(_area_label)

    clean = clean.drop_duplicates().drop_duplicates(subset=["booking_id"], keep="first")
    clean["booked_at"] = _parse_mixed_dates(clean["booked_at"])
    clean["scheduled_for"] = _parse_mixed_dates(clean["scheduled_for"])
    invalid_dates = int((clean["booked_at"].isna() | clean["scheduled_for"].isna()).sum())
    before_critical = len(clean)
    clean = clean.dropna(subset=["booking_id", "customer_id", "booked_at", "scheduled_for"])
    dropped_critical = before_critical - len(clean)

    prices = pd.to_numeric(clean["quoted_price_pkr"], errors="coerce")
    invalid_price_mask = (
        (prices.isna() & clean["quoted_price_pkr"].notna())
        | (prices.notna() & ((prices <= 0) | (prices >= 1_000_000)))
    )
    invalid_prices = int(invalid_price_mask.sum())
    prices = prices.mask((prices <= 0) | (prices >= 1_000_000))
    service_median = prices.groupby(clean["service_id"]).transform("median")
    imputed = int(prices.isna().sum())
    prices = prices.fillna(service_median)
    overall_median = prices.median()
    if pd.notna(overall_median):
        prices = prices.fillna(overall_median)
    clean["quoted_price_pkr"] = prices

    clean["area"] = clean["area"].fillna("Unknown")
    clean["channel"] = clean["channel"].fillna("Unknown")
    clean["status"] = clean["status"].fillna("Pending")
    lead_days = (clean["scheduled_for"].dt.normalize() - clean["booked_at"].dt.normalize()).dt.days
    invalid_order = int((lead_days < 0).sum())
    clean = clean.loc[lead_days >= 0].reset_index(drop=True)

    quality = {
        "Input rows": len(raw), "Exact duplicate rows": exact_duplicates,
        "Duplicate booking IDs": duplicate_ids, "Missing input cells": input_missing,
        "Invalid booking / scheduled timestamps": invalid_dates,
        "Missing input prices": price_missing, "Invalid or sentinel prices": invalid_prices,
        "Prices imputed": imputed, "Rows removed for missing IDs / dates": dropped_critical,
        "Rows removed for date order": invalid_order, "Output rows": len(clean),
        "Missing output cells": int(clean.isna().sum().sum()),
    }
    return clean, quality


def _clean_customers(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    _require_columns(raw, "Customers")
    clean = raw.copy()
    exact_duplicates = int(clean.duplicated().sum())
    duplicate_ids = int(clean["customer_id"].duplicated().sum())
    input_missing = int(clean.isna().sum().sum())
    for column in ["customer_id", "full_name", "gender", "email", "phone", "area", "city", "preferred_language"]:
        clean[column] = _text(clean[column])

    clean = clean.drop_duplicates().drop_duplicates(subset=["customer_id"], keep="first")
    clean["full_name"] = clean["full_name"].str.title()
    gender_map = {"f": "F", "female": "F", "m": "M", "male": "M"}
    clean["gender"] = clean["gender"].str.lower().map(gender_map).fillna("Unknown")
    clean["area"] = clean["area"].map(_area_label).fillna("Unknown")
    clean["city"] = clean["city"].str.title().replace({"Khi": "Karachi"}).fillna("Karachi")
    clean["preferred_language"] = clean["preferred_language"].str.title().fillna("Unknown")

    clean["email"] = clean["email"].str.lower()
    valid_email = clean["email"].str.contains(r"^[\w.\-+]+@[\w.\-]+\.\w+$", regex=True, na=False)
    invalid_emails = int((~valid_email).sum())
    clean.loc[~valid_email, "email"] = pd.NA
    clean["email"] = clean["email"].fillna("not_provided@example.pk")
    phone_digits = clean["phone"].str.replace(r"\D", "", regex=True)
    clean["phone"] = phone_digits.map(lambda value: f"{value[:4]}-{value[4:]}" if pd.notna(value) and len(value) == 11 else "Unknown")

    clean["signup_date"] = _parse_mixed_dates(clean["signup_date"])
    bad_signup = int(clean["signup_date"].isna().sum())
    before_critical = len(clean)
    clean = clean.dropna(subset=["customer_id", "signup_date"])
    dropped_critical = before_critical - len(clean)
    clean = clean.reset_index(drop=True)
    quality = {
        "Input rows": len(raw), "Exact duplicate rows": exact_duplicates,
        "Duplicate customer IDs": duplicate_ids, "Missing input cells": input_missing,
        "Invalid or missing emails": invalid_emails, "Invalid signup dates": bad_signup,
        "Rows removed for missing IDs / dates": dropped_critical,
        "Output rows": len(clean), "Missing output cells": int(clean.isna().sum().sum()),
        "Canonical areas": int(clean["area"].nunique()),
    }
    return clean, quality


def _clean_payments(raw: pd.DataFrame, bookings: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    _require_columns(raw, "Payments")
    clean = raw.copy()
    exact_duplicates = int(clean.duplicated().sum())
    duplicate_ids = int(clean["payment_id"].duplicated().sum())
    duplicate_booking_refs = int(clean["booking_id"].duplicated().sum())
    input_missing = int(clean.isna().sum().sum())
    for column in ["payment_id", "booking_id", "method"]:
        clean[column] = _text(clean[column])
    clean = clean.drop_duplicates().drop_duplicates(subset=["payment_id"], keep="first")

    method_map = {
        "card": "Card", "credit card": "Card", "debit card": "Card",
        "cash on service": "Cash on Service", "cash": "Cash on Service", "cos": "Cash on Service",
        "jazzcash": "JazzCash", "jazz cash": "JazzCash", "easypaisa": "EasyPaisa",
        "easy paisa": "EasyPaisa", "raast": "Raast", "sahulat wallet": "Sahulat Wallet",
    }
    method = clean["method"].str.lower().map(method_map)
    clean["method"] = method.fillna(clean["method"].str.title()).fillna("Unknown")

    amount_text = clean["amount_pkr"].astype("string").str.replace(r"[^\d.\-]", "", regex=True)
    amount = pd.to_numeric(amount_text, errors="coerce")
    invalid_amount_mask = (
        (amount.isna() & clean["amount_pkr"].notna())
        | (amount.notna() & (amount <= 0))
    )
    extreme_amount_mask = amount >= 100_000
    invalid_amounts = int(invalid_amount_mask.sum())
    extreme_amounts = int(extreme_amount_mask.sum())
    amount = amount.mask((amount <= 0) | (amount >= 100_000))
    price_lookup = bookings.drop_duplicates("booking_id").set_index("booking_id")["quoted_price_pkr"]
    mapped_price = clean["booking_id"].map(price_lookup)
    amount_before_impute = int(amount.isna().sum())
    amount = amount.fillna(mapped_price)
    after_booking_match = int(amount.isna().sum())
    median_amount = amount.median()
    if pd.notna(median_amount):
        amount = amount.fillna(median_amount)
    clean["amount_pkr"] = amount

    fraud_map = {"0": 0, "0.0": 0, "false": 0, "no": 0, "1": 1, "1.0": 1, "true": 1, "yes": 1}
    clean["is_flagged_fraud"] = (
        clean["is_flagged_fraud"].astype("string").str.strip().str.lower()
        .map(fraud_map).fillna(0).astype(int)
    )
    clean["paid_at"] = _parse_mixed_dates(clean["paid_at"])
    before_critical = len(clean)
    clean = clean.dropna(subset=["payment_id", "booking_id", "paid_at"])
    dropped_critical = before_critical - len(clean)
    known_booking_ids = set(bookings["booking_id"].dropna().astype(str))
    unmatched_booking_refs = int((~clean["booking_id"].astype(str).isin(known_booking_ids)).sum())
    clean = clean.reset_index(drop=True)
    quality = {
        "Input rows": len(raw), "Exact duplicate rows": exact_duplicates,
        "Duplicate payment IDs": duplicate_ids, "Repeated booking references": duplicate_booking_refs,
        "Missing input cells": input_missing, "Invalid / non-positive amounts": invalid_amounts,
        "Extreme amounts (>= PKR 100,000)": extreme_amounts,
        "Unmatched booking references": unmatched_booking_refs,
        "Amounts imputed from booking / median": amount_before_impute,
        "Still missing after booking match": after_booking_match,
        "Rows removed for missing IDs / dates": dropped_critical,
        "Output rows": len(clean), "Missing output cells": int(clean.isna().sum().sum()),
        "Flagged transactions": int(clean["is_flagged_fraud"].sum()),
    }
    return clean, quality


def _process_files(bookings_bytes: bytes, customers_bytes: bytes, payments_bytes: bytes):
    raw_bookings = _read_csv(bookings_bytes)
    raw_customers = _read_csv(customers_bytes)
    raw_payments = _read_csv(payments_bytes)
    bookings, booking_quality = _clean_bookings(raw_bookings)
    customers, customer_quality = _clean_customers(raw_customers)
    payments, payment_quality = _clean_payments(raw_payments, bookings)
    return {
        "bookings": bookings,
        "customers": customers,
        "payments": payments,
        "quality": {
            "Bookings": booking_quality,
            "Customers": customer_quality,
            "Payments": payment_quality,
        },
    }


def _pkr(value: float | int, compact: bool = False) -> str:
    if pd.isna(value):
        return "—"
    value = float(value)
    if compact and abs(value) >= 1_000_000:
        return f"PKR {value / 1_000_000:.2f}M"
    if compact and abs(value) >= 10_000:
        return f"PKR {value / 1_000:.1f}k"
    return f"PKR {value:,.0f}"


def _plotly(fig, height: int = 370, legend: bool = True):
    fig.update_layout(
        height=max(height, 450),
        margin=dict(l=42, r=36, t=124 if legend else 76, b=68),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family="Aptos, Segoe UI, sans-serif", color=INK, size=11),
        title_font=dict(size=13, color=INK),
        hoverlabel=dict(bgcolor=INK, font_color="white"),
    )
    if legend:
        fig.update_layout(
            title=dict(x=0.01, y=0.91, xanchor="left", yanchor="top", font=dict(size=13)),
            legend=dict(orientation="h", yanchor="bottom", y=1.16, xanchor="left", x=0, font=dict(size=10)),
        )
    else:
        fig.update_layout(showlegend=False)
    fig.update_xaxes(showgrid=True, gridcolor=GRID, zeroline=False, linecolor=GRID, automargin=True, tickfont=dict(size=10), title_font=dict(size=11))
    fig.update_yaxes(showgrid=False, zeroline=False, linecolor=GRID, automargin=True, tickfont=dict(size=10), title_font=dict(size=11))
    return fig


def _show_chart(container, figure, alt: str, height: int = 370, legend: bool = True):
    container.plotly_chart(
        _plotly(figure, height, legend),
        width="stretch",
        alt=alt,
        config={"displayModeBar": False},
    )


def _show_overview_chart(figure, alt: str, height: int, left_margin: int = 54):
    figure.update_layout(
        height=height,
        margin=dict(l=left_margin, r=40, t=128, b=72),
        font=dict(family="Aptos, Segoe UI, sans-serif", size=11, color=INK),
        title=dict(x=0.01, y=0.91, xanchor="left", yanchor="top", font=dict(size=13, color=INK)),
        legend=dict(orientation="h", yanchor="bottom", y=1.16, xanchor="left", x=0, font=dict(size=10)),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
    )
    figure.update_xaxes(automargin=True, tickfont=dict(size=10, color=INK), title_font=dict(size=11, color=INK))
    figure.update_yaxes(automargin=True, tickfont=dict(size=10, color=INK), title_font=dict(size=11, color=INK))
    st.plotly_chart(figure, width="stretch", height=height, alt=alt, config={"displayModeBar": False})


def _section_intro(kicker: str, title: str, copy: str):
    st.html(f'<div class="section-kicker">{kicker}</div>')
    st.subheader(title)
    st.caption(copy)


def _empty(message: str):
    st.info(message)


def _quality_table(quality: dict[str, dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for dataset, metrics in quality.items():
        for metric, value in metrics.items():
            rows.append({"Dataset": dataset, "Check": metric, "Result": value})
    return pd.DataFrame(rows)


DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent
SOURCE_NAMES = {"Bookings": "bookings_messy.csv", "Customers": "customers_messy.csv", "Payments": "payments_messy.csv"}

with st.sidebar:
    st.html("<div class='section-kicker'>SAHULAT • FEMHACK 2026</div>")
    st.markdown("## Workspace")
    st.caption(f"Three CSV files load automatically from `{DEFAULT_DATA_DIR}`")
    st.divider()
    page = st.radio(
        "Explore",
        ["Overview", "Bookings", "Customers", "Payments & risk", "Prediction", "Data quality"],
        label_visibility="collapsed",
    )


st.html(
    """
    <div class="hero">
      <div class="eyebrow">KARACHI SERVICE OPERATIONS · FEMHACK 2026</div>
      <h1>Sahulat Insights</h1>
      <p>A clear view of bookings, customers, and payments — with the notebook’s cleaning steps built in.</p>
    </div>
    """,
)

source_payloads = {}
for dataset, filename in SOURCE_NAMES.items():
    path = DEFAULT_DATA_DIR / filename
    source_payloads[dataset] = path.read_bytes() if path.is_file() else None

if any(payload is None for payload in source_payloads.values()):
    st.html("<div class='section-kicker'>01 ? INPUT</div>")
    st.subheader("Source files not found")
    st.warning(f"Expected bookings_messy.csv, customers_messy.csv, and payments_messy.csv in {DEFAULT_DATA_DIR}.")
    st.stop()

try:
    with st.spinner("Cleaning source files and preparing the dashboard…"):
        data = _process_files(source_payloads["Bookings"], source_payloads["Customers"], source_payloads["Payments"])
except Exception as exc:
    st.error(f"Could not prepare the dashboard: {exc}")
    st.stop()

bookings = data["bookings"]
customers = data["customers"]
payments = data["payments"]
quality = data["quality"]

if bookings.empty:
    st.error("No valid bookings remain after cleaning. Check booking IDs, customer IDs, and both date columns.")
    st.stop()

with st.sidebar:
    st.markdown("### Filters")
    min_day = bookings["booked_at"].min().date()
    max_day = bookings["booked_at"].max().date()
    selected_dates = st.date_input(
        "Booking date range",
        value=(min_day, max_day),
        min_value=min_day,
        max_value=max_day,
        format="YYYY/MM/DD",
    )
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        date_start, date_end = selected_dates
    elif isinstance(selected_dates, tuple) and len(selected_dates) == 1:
        date_start = date_end = selected_dates[0]
    else:
        date_start, date_end = min_day, max_day
    areas = sorted(bookings["area"].dropna().astype(str).unique().tolist())
    channels = sorted(bookings["channel"].dropna().astype(str).unique().tolist())
    statuses = sorted(bookings["status"].dropna().astype(str).unique().tolist())
    payment_methods = sorted(payments["method"].dropna().astype(str).unique().tolist())
    selected_areas = st.multiselect("Karachi areas", areas, default=areas)
    selected_channels = st.multiselect("Booking channels", channels, default=channels)
    selected_statuses = st.multiselect("Booking status", statuses, default=statuses)
    selected_methods = st.multiselect("Payment method", payment_methods, default=payment_methods)
    selected_review = st.multiselect("Payment review flag", ["Clear", "Flagged"], default=["Clear", "Flagged"])
    st.caption("The date filter follows booking date. Payment figures also follow the selected method and review flag.")

filtered_bookings = bookings.loc[
    bookings["booked_at"].dt.date.between(date_start, date_end)
    & bookings["area"].isin(selected_areas)
    & bookings["channel"].isin(selected_channels)
    & bookings["status"].isin(selected_statuses)
].copy()
filtered_bookings["lead_time_days"] = (
    filtered_bookings["scheduled_for"].dt.normalize() - filtered_bookings["booked_at"].dt.normalize()
).dt.days
payment_review_label = payments["is_flagged_fraud"].map({0: "Clear", 1: "Flagged"})
filtered_payments = payments.loc[
    payments["booking_id"].isin(filtered_bookings["booking_id"])
    & payments["method"].isin(selected_methods)
    & payment_review_label.isin(selected_review)
].copy()


def _show_top_metrics():
    total = len(filtered_bookings)
    completed = int(filtered_bookings["status"].eq("Completed").sum())
    cancel_count = int(filtered_bookings["status"].isin(["Cancelled", "No-Show"]).sum())
    revenue = float(filtered_payments["amount_pkr"].sum()) if not filtered_payments.empty else 0
    fraud = int(filtered_payments["is_flagged_fraud"].sum()) if not filtered_payments.empty else 0
    with st.container(horizontal=True, gap="small"):
        st.metric("Bookings", f"{total:,}", help="Cleaned booking records in the current filters")
        st.metric("Completed", f"{100 * completed / total:.1f}%" if total else "—", help=f"{completed:,} completed bookings")
        st.metric("Cancelled + no-show", f"{100 * cancel_count / total:.1f}%" if total else "—", help=f"{cancel_count:,} bookings")
        st.metric("Collected payments", _pkr(revenue, compact=True), help="Sum of payment rows linked to filtered bookings")
        st.metric("Flagged payments", f"{fraud:,}", help="Transactions marked for review in the source data")


def _render_overview():
    _section_intro("02 · OVERVIEW", "The service pulse", "Booking outcomes, demand, and payment activity for the selected dates and areas.")
    _show_top_metrics()
    if filtered_bookings.empty:
        _empty("No bookings match the current filters. Widen the date range or select more areas, channels, or statuses.")
        return

    completed_rate = 100 * filtered_bookings["status"].eq("Completed").mean()
    lost_rate = 100 * filtered_bookings["status"].isin(["Cancelled", "No-Show"]).mean()
    top_area = filtered_bookings["area"].value_counts().idxmax()
    top_channel = filtered_bookings["channel"].value_counts().idxmax()
    st.markdown(
        f"<div class='insight'><b>Reading the current selection:</b> {html_escape(str(top_area))} leads booking volume, "
        f"{completed_rate:.1f}% of bookings are completed, and {lost_rate:.1f}% are cancelled or no-show. "
        f"{html_escape(str(top_channel))} is the most-used booking channel.</div>",
    )

    monthly = (
        filtered_bookings.assign(month=filtered_bookings["booked_at"].dt.to_period("M").dt.to_timestamp())
        .groupby(["month", "status"], as_index=False).size().rename(columns={"size": "Bookings"})
    )
    if not monthly.empty:
        trend = px.area(
            monthly, x="month", y="Bookings", color="status", color_discrete_map=STATUS_COLORS,
            category_orders={"status": ["Completed", "In Progress", "Pending", "Cancelled", "No-Show"]},
            title="Monthly bookings by outcome",
        )
        trend.update_xaxes(title="", dtick="M2", tickformat="%b %Y")
        trend.update_yaxes(title="Bookings")
        _show_overview_chart(trend, "Monthly booking volume by status", 460)

    status_counts = filtered_bookings["status"].value_counts().rename_axis("Status").reset_index(name="Bookings")
    status_fig = px.pie(
        status_counts, names="Status", values="Bookings", hole=.68, color="Status",
        color_discrete_map=STATUS_COLORS, title="Booking outcome mix",
    )
    status_fig.update_traces(
        textinfo="none",
        hovertemplate="%{label}: %{value:,} bookings (%{percent})<extra></extra>",
        marker=dict(line=dict(color=SURFACE, width=3)),
    )
    status_fig.add_annotation(text=f"{len(filtered_bookings):,}<br><span style='font-size:11px'>bookings</span>", showarrow=False, font=dict(size=20, color=INK))
    status_fig.update_layout(showlegend=True)
    _show_overview_chart(status_fig, "Share of bookings by status", 460)

    area_status = filtered_bookings.groupby(["area", "status"], as_index=False).size().rename(columns={"size": "Bookings"})
    area_order = filtered_bookings["area"].value_counts().sort_values().index.tolist()
    area_fig = px.bar(
        area_status, x="Bookings", y="area", color="status", orientation="h", barmode="stack",
        color_discrete_map=STATUS_COLORS, category_orders={"area": area_order},
        title="Demand and fulfillment by Karachi area",
    )
    area_fig.update_xaxes(title="Bookings")
    area_fig.update_yaxes(title="", automargin=True)
    _show_overview_chart(
        area_fig,
        "Booking demand and status by Karachi area",
        max(460, 32 * len(area_order) + 130),
        left_margin=180,
    )


def _render_bookings():
    _section_intro("03 · BOOKINGS", "Demand, timing, and channel", "Explore local demand, completion patterns, service lead times, and quoted prices.")
    _show_top_metrics()
    if filtered_bookings.empty:
        _empty("No bookings match the current filters.")
        return

    channel_counts = filtered_bookings["channel"].value_counts().rename_axis("Channel").reset_index(name="Bookings")
    channel_fig = px.bar(
        channel_counts, x="Channel", y="Bookings", color="Channel", text="Bookings",
        color_discrete_map=CHANNEL_COLORS, title="Bookings by channel",
    )
    channel_fig.update_traces(textposition="outside")
    channel_fig.update_layout(showlegend=False)
    _show_chart(st, channel_fig, "Booking counts by channel", 420, legend=False)

    price_fig = px.box(
        filtered_bookings.dropna(subset=["quoted_price_pkr"]), x="channel", y="quoted_price_pkr",
        color="channel", points="outliers", color_discrete_map=CHANNEL_COLORS,
        title="Quoted price distribution by channel",
        category_orders={"channel": ["App", "Web", "AI Assistant", "Unknown"]},
    )
    price_fig.update_layout(showlegend=False)
    price_fig.update_xaxes(title="Channel")
    price_fig.update_yaxes(title="Quoted price (PKR)", tickprefix="PKR ", separatethousands=True)
    _show_chart(st, price_fig, "Quoted price distributions by booking channel", 420, legend=False)

    lead_fig = px.histogram(
        filtered_bookings, x="lead_time_days", nbins=24, color_discrete_sequence=[EMERALD],
        title="Days between booking and scheduled service",
    )
    lead_fig.update_xaxes(title="Lead time (days)")
    lead_fig.update_yaxes(title="Bookings")
    _show_chart(st, lead_fig, "Booking lead time in days", 420, legend=False)

    monthly_channel = (
        filtered_bookings.assign(month=filtered_bookings["booked_at"].dt.to_period("M").dt.to_timestamp())
        .groupby(["month", "channel"], as_index=False).size().rename(columns={"size": "Bookings"})
    )
    channel_trend = px.line(
        monthly_channel, x="month", y="Bookings", color="channel", markers=True,
        color_discrete_map=CHANNEL_COLORS, title="Channel adoption over time",
    )
    channel_trend.update_xaxes(title="", dtick="M2", tickformat="%b %Y")
    channel_trend.update_yaxes(title="Bookings")
    _show_chart(st, channel_trend, "Monthly bookings by channel", 420)

    service_summary = (
        filtered_bookings.groupby("service_id", as_index=False)
        .agg(
            Bookings=("booking_id", "count"),
            Completion_Rate=("status", lambda values: 100 * values.eq("Completed").mean()),
            Median_Quote=("quoted_price_pkr", "median"),
        )
    )
    service_summary = service_summary.sort_values("Bookings", ascending=True)
    service_fig = px.bar(
        service_summary, x="Bookings", y="service_id", orientation="h",
        color="Completion_Rate", color_continuous_scale=[MINT, EMERALD],
        hover_data={"Median_Quote": ":,.0f", "Completion_Rate": ":.1f"},
        title="Service demand and completion rate",
    )
    service_fig.update_coloraxes(showscale=False)
    service_fig.update_xaxes(title="Bookings")
    service_fig.update_yaxes(title="Service ID", automargin=True)
    st.markdown("### Service performance")
    _show_chart(st, service_fig, "Booking demand by service, colored by completion rate", max(400, 26 * len(service_summary) + 90), legend=False)

    st.markdown("### Booking explorer")
    explorer_cols = ["booking_id", "customer_id", "area", "service_id", "booked_at", "scheduled_for", "status", "quoted_price_pkr", "channel", "lead_time_days"]
    view = filtered_bookings[explorer_cols].sort_values("booked_at", ascending=False)
    st.dataframe(view, width="stretch", hide_index=True, height=360, alt="Filtered booking records")


def _render_customers():
    _section_intro("04 · CUSTOMERS", "Who Sahulat serves", "Customer mix, preferred language, and local footprint. Direct contact details are kept out of the dashboard.")
    _show_top_metrics()
    if customers.empty:
        _empty("No customer profiles remain after cleaning.")
        return

    gender = customers["gender"].value_counts().rename_axis("Gender").reset_index(name="Customers")
    gender_fig = px.pie(gender, names="Gender", values="Customers", hole=.56, color_discrete_sequence=[EMERALD, MINT, SLATE], title="Customer profile mix")
    _show_chart(st, gender_fig, "Cleaned customer profiles by gender", 420)

    language = customers["preferred_language"].value_counts().rename_axis("Language").reset_index(name="Customers")
    language_fig = px.bar(language, x="Language", y="Customers", color_discrete_sequence=[EMERALD], text="Customers", title="Preferred language")
    language_fig.update_traces(textposition="outside")
    _show_chart(st, language_fig, "Cleaned customer profiles by preferred language", 420, legend=False)

    area_counts = customers["area"].value_counts().sort_values().rename_axis("Area").reset_index(name="Customers")
    cust_area_fig = px.bar(area_counts, x="Customers", y="Area", orientation="h", color_discrete_sequence=[EMERALD], title="Customer profiles by area")
    cust_area_fig.update_yaxes(automargin=True)
    _show_chart(st, cust_area_fig, "Customer profile counts by area", max(390, 28 * len(area_counts) + 90), legend=False)

    non_pii = customers[["customer_id", "gender", "area", "city", "signup_date", "preferred_language"]]
    booked_customers = filtered_bookings[["customer_id", "booking_id", "status", "area"]].merge(
        non_pii[["customer_id", "gender", "preferred_language"]], on="customer_id", how="left"
    )
    booked_customers["gender"] = booked_customers["gender"].fillna("Unknown")
    booked_customers["preferred_language"] = booked_customers["preferred_language"].fillna("Unknown")
    segment = booked_customers.groupby(["preferred_language", "gender"], as_index=False).size().rename(columns={"size": "Bookings"})
    segment_fig = px.bar(
        segment, x="preferred_language", y="Bookings", color="gender", barmode="group",
        color_discrete_map={"F": EMERALD, "M": GOLD, "Unknown": SLATE}, title="Filtered bookings by preferred language and gender",
    )
    segment_fig.update_xaxes(title="Preferred language")
    _show_chart(st, segment_fig, "Filtered bookings by customer language and gender", 350)

    st.caption("Customer profile counts use the full cleaned customer file. The segment chart is limited to bookings in the current filters.")
    profile_summary = (
        booked_customers.groupby(["preferred_language", "gender"], as_index=False)
        .agg(Bookings=("booking_id", "count"), Unique_customers=("customer_id", "nunique"))
        .sort_values("Bookings", ascending=False)
    )
    st.dataframe(profile_summary, width="stretch", hide_index=True, alt="Booking counts and unique customers by language and gender")


def _render_payments():
    _section_intro("05 · PAYMENTS & RISK", "Collected value and review signals", "Payment-method performance and source fraud flags for transactions linked to the current booking selection.")
    _show_top_metrics()
    if filtered_payments.empty:
        _empty("No payment transactions are linked to the bookings in the current selection.")
        return

    method_summary = (
        filtered_payments.groupby("method", as_index=False)
        .agg(Revenue_PKR=("amount_pkr", "sum"), Transactions=("payment_id", "count"), Flagged=("is_flagged_fraud", "sum"))
    )
    method_summary["Flag_rate_pct"] = 100 * method_summary["Flagged"] / method_summary["Transactions"]
    method_summary = method_summary.sort_values("Revenue_PKR", ascending=True)
    revenue_fig = px.bar(
        method_summary, x="Revenue_PKR", y="method", orientation="h", color="method",
        color_discrete_sequence=METHOD_COLORS, text="Transactions", title="Collected amount by payment method",
        hover_data={"Revenue_PKR": ":,.0f", "Transactions": True, "Flagged": True, "Flag_rate_pct": ":.2f"},
    )
    revenue_fig.update_layout(showlegend=False)
    revenue_fig.update_xaxes(title="Collected amount (PKR)", tickprefix="PKR ", separatethousands=True)
    revenue_fig.update_yaxes(title="")
    _show_chart(st, revenue_fig, "Collected payment amount by payment method", 420, legend=False)

    fraud_fig = px.bar(
        method_summary.sort_values("Flag_rate_pct", ascending=True), x="Flag_rate_pct", y="method", orientation="h",
        color="Flag_rate_pct", color_continuous_scale=[PALE_MINT, EMERALD],
        title="Flagged transaction rate by method", hover_data={"Flagged": True, "Transactions": True},
    )
    fraud_fig.update_coloraxes(showscale=False)
    fraud_fig.update_xaxes(title="Flagged transactions (%)")
    fraud_fig.update_yaxes(title="")
    _show_chart(st, fraud_fig, "Flagged transaction rate by payment method", 420, legend=False)

    flagged = filtered_payments.loc[filtered_payments["is_flagged_fraud"].eq(1), ["payment_id", "booking_id", "method", "amount_pkr", "paid_at"]]
    st.markdown("### Transactions flagged for review")
    if flagged.empty:
        st.success("No transactions are flagged in this selection.")
    else:
        st.dataframe(flagged.sort_values("amount_pkr", ascending=False), width="stretch", hide_index=True, height=260, alt="Transactions marked for review")
    st.caption("A fraud flag is the notebook’s input label. It indicates a review signal; it does not establish that fraud occurred.")


def _lead_band(days: int) -> str:
    if days == 0:
        return "Same day"
    if days <= 2:
        return "1–2 days"
    if days <= 6:
        return "3–6 days"
    if days <= 13:
        return "7–13 days"
    return "14+ days"


def _price_band(value: float, lower: float, upper: float) -> str:
    if value <= lower:
        return "Lower price"
    if value <= upper:
        return "Typical price"
    return "Higher price"


def _render_prediction():
    _section_intro(
        "06 · PREDICTION",
        "Estimate booking outcome risk",
        "Enter a proposed booking and compare it with completed, cancelled, and no-show records in the loaded history.",
    )
    final_statuses = ["Completed", "Cancelled", "No-Show"]
    history = bookings.loc[bookings["status"].isin(final_statuses)].copy()
    if len(history) < 50:
        st.warning("There are not enough finalized historical bookings to make a useful estimate.")
        return

    profile = customers[["customer_id", "preferred_language"]].drop_duplicates("customer_id")
    history = history.merge(profile, on="customer_id", how="left", validate="many_to_one")
    history["preferred_language"] = history["preferred_language"].fillna("Unknown")
    history["cancel_or_no_show"] = history["status"].isin(["Cancelled", "No-Show"]).astype(int)
    history["lead_time_days"] = (history["scheduled_for"].dt.normalize() - history["booked_at"].dt.normalize()).dt.days
    lower_price = float(history["quoted_price_pkr"].quantile(.25))
    upper_price = float(history["quoted_price_pkr"].quantile(.75))
    history["price_band"] = history["quoted_price_pkr"].apply(lambda x: _price_band(float(x), lower_price, upper_price))
    history["lead_band"] = history["lead_time_days"].map(_lead_band)
    history["area"] = history["area"].fillna("Unknown")
    history["service_id"] = history["service_id"].fillna("Unknown")
    history["channel"] = history["channel"].fillna("Unknown")
    baseline = float(history["cancel_or_no_show"].mean())

    with st.form("booking_risk_form"):
        first = st.columns(3)
        area_options = sorted(history["area"].astype(str).unique())
        service_options = sorted(history["service_id"].astype(str).unique())
        channel_options = sorted(history["channel"].astype(str).unique())
        language_options = sorted(history["preferred_language"].astype(str).unique())
        selected_area = first[0].selectbox("Service area", area_options)
        selected_service = first[1].selectbox("Service ID", service_options)
        selected_channel = first[2].selectbox("Booking channel", channel_options)
        second = st.columns(3)
        selected_language = second[0].selectbox("Preferred language", language_options)
        quoted_price = second[1].number_input("Quoted price (PKR)", min_value=100.0, max_value=100_000.0, value=3_500.0, step=100.0)
        lead_days = second[2].number_input("Days until service", min_value=0, max_value=90, value=3, step=1)
        submitted = st.form_submit_button("Estimate outcome", type="primary", width="stretch")

    st.caption(f"Estimate uses {len(history):,} finalized bookings. Pending and in-progress records are excluded from outcome rates.")
    if not submitted:
        st.info("Enter booking details above and select **Estimate outcome**.")
        return

    inputs = {
        "Area": ("area", selected_area),
        "Service": ("service_id", selected_service),
        "Channel": ("channel", selected_channel),
        "Language": ("preferred_language", selected_language),
        "Price band": ("price_band", _price_band(float(quoted_price), lower_price, upper_price)),
        "Lead time": ("lead_band", _lead_band(int(lead_days))),
    }
    feature_rates = []
    for label, (column, value) in inputs.items():
        matched = history.loc[history[column].astype(str).eq(str(value))]
        count = len(matched)
        events = int(matched["cancel_or_no_show"].sum())
        smoothed = (events + 30 * baseline) / (count + 30)
        feature_rates.append({"Factor": label, "Historical bookings": count, "Smoothed risk": smoothed})
    risk = .30 * baseline + .70 * float(pd.Series([row["Smoothed risk"] for row in feature_rates]).mean())
    risk = min(max(risk, 0.0), 1.0)
    completion = 1.0 - risk
    band = "Lower" if risk < .18 else "Moderate" if risk < .32 else "Elevated"

    left, right = st.columns([1, 1.35])
    with left.container(border=True):
        st.metric("Estimated cancellation / no-show risk", f"{risk:.1%}")
        st.caption(f"Risk band: {band}")
        st.metric("Estimated completion likelihood", f"{completion:.1%}")
        st.caption(f"Historical baseline: {baseline:.1%} among finalized bookings.")
    outcome_fig = px.pie(
        names=["Cancel / no-show", "Completed"],
        values=[risk, completion],
        hole=.72,
        color=["Cancel / no-show", "Completed"],
        color_discrete_map={"Cancel / no-show": CORAL, "Completed": EMERALD},
    )
    outcome_fig.update_traces(textinfo="percent", textposition="inside", marker=dict(line=dict(color=SURFACE, width=3)))
    outcome_fig.add_annotation(text=f"{risk:.0%}<br><span style='font-size:11px'>risk estimate</span>", showarrow=False, font=dict(size=20, color=INK))
    _show_chart(right, outcome_fig, "Estimated cancellation or no-show risk compared with completion likelihood", 310, legend=False)

    evidence = pd.DataFrame(feature_rates)
    evidence["Smoothed risk"] = evidence["Smoothed risk"].map(lambda x: f"{x:.1%}")
    st.markdown("### Historical signals behind this estimate")
    st.dataframe(evidence, width="stretch", hide_index=True, alt="Smoothed historical outcome rates for the chosen booking factors")
    st.caption("This is a lightweight historical-rate estimate, not a trained machine-learning model or a guarantee. It describes past associations and does not establish that any factor causes cancellations.")


def _render_quality():
    _section_intro("07 · DATA QUALITY", "Cleaning you can inspect", "The cleaning sequence follows the notebook: normalize labels, remove duplicate keys, parse mixed dates, correct invalid amounts, then apply logical checks.")
    quality_frame = _quality_table(quality)
    row = st.columns(4)
    row[0].metric("Booking records", f"{len(bookings):,}", help="After deduplication, required-date checks, and chronology checks")
    row[1].metric("Customer profiles", f"{len(customers):,}", help="Unique customer IDs with parseable signup dates")
    row[2].metric("Payment transactions", f"{len(payments):,}", help="Unique payment IDs with parseable payment dates")
    row[3].metric("Canonical areas", f"{bookings['area'].nunique():,}", help="Distinct booking-area labels after normalization")

    st.markdown("### Before and after checks")
    st.dataframe(quality_frame, width="stretch", hide_index=True, height=470, alt="Cleaning quality checks by dataset")
    with st.expander("Cleaning rules and interpretation"):
        st.markdown(
            """
            - **Bookings:** exact duplicate rows and repeated `booking_id` values are removed; mixed booking and service dates are parsed; rows missing a booking ID, customer ID, or valid date are dropped. Non-positive and sentinel prices at or above PKR 1,000,000 are treated as missing, then filled with a service median and an overall median where available. A scheduled date before the booking date is excluded.
            - **Customers:** duplicate rows and IDs are removed; gender, city, area, and language labels are standardized; invalid or missing emails receive the notebook’s `not_provided@example.pk` placeholder; 11-digit phone values are formatted. Records without a customer ID or valid signup date are dropped.
            - **Payments:** payment methods are mapped to the notebook’s six canonical labels; amount strings are converted to PKR numbers; non-positive and amounts at or above PKR 100,000 follow the notebook’s payment-cleaning code and are treated as missing. Missing amounts first use the linked booking quote, then the remaining payment median. Fraud values are standardized to 0/1.
            - **Revenue:** totals include all cleaned payment rows, including flagged rows, because the notebook reports collected amounts across the complete payment file. A flag is a review signal, not a confirmed finding.
            - **Join behavior:** booking KPIs count booking rows once. Payment totals count transaction rows. Customer charts use profile records or non-identifying profile fields; full name, email, and phone are not displayed.
            """
        )


if page == "Overview":
    _render_overview()
elif page == "Bookings":
    _render_bookings()
elif page == "Customers":
    _render_customers()
elif page == "Payments & risk":
    _render_payments()
elif page == "Prediction":
    _render_prediction()
else:
    _render_quality()

st.markdown("---")
st.html(
    "<p class='quiet'>Sahulat Insights · EDA dashboard based on the Sahulat Data Cleaning & EDA notebook. "
    "Charts and prediction signals update with the sidebar filters.</p>"
)

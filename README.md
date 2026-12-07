# Sahulat Data Cleaning & Exploratory Data Analysis (FemHack 2026)

An end-to-end data cleaning, validation, and exploratory data analysis (EDA) pipeline built for **Sahulat**, a home-services marketplace operating in Karachi. This project transforms raw, inconsistent operational logs across bookings, customers, and payments into an analysis-ready master dataset with automated quality checks and business recommendations.

---

## Project Overview

The notebook (`Sahulat_EDA_FemHack_2026.ipynb`) ingests three raw operational tables, resolves structural and semantic data quality issues, merges them into a unified analytical view (`8,073 rows × 23 columns`), and uncovers actionable insights on regional demand, payment behavior, channel adoption, and fraud risk.

### Dataset Pipeline Summary

| Dataset | Raw Input | Cleaned Output | Key Transformations |
| :--- | :--- | :--- | :--- |
| **Bookings** | `bookings_messy.csv` (8,133 rows) | `bookings_cleaned.csv` (8,073 rows) | Removed 60 duplicates, parsed mixed timestamps (`booked_at`, `scheduled_for`), standardized casing (`status`, `channel`, `area`), imputed 149 missing and 20 invalid prices (`-1`, `9,999,999`) via service-level medians, and enforced `scheduled_for >= booked_at`. |
| **Customers** | `customers_messy.csv` (1,225 rows) | `customers_cleaned.csv` (1,200 rows) | Deduplicated profiles, consolidated 38 messy neighborhood variants into 12 canonical Karachi areas, normalized `KHI` to `Karachi`, validated emails, and formatted Pakistani phone numbers (`03XX-XXXXXXX`). |
| **Payments** | `payments_messy.csv` (5,088 rows) | `payments_cleaned.csv` (5,088 rows) | Converted `amount_pkr` to numeric (`float64`), parsed `paid_at` timestamps, unified payment method labels (e.g., `jazz cash` → `JazzCash`) into 6 channels, and validated binary fraud flags. |

---

## Automated Data Quality Verification

Before visualization and reporting, the pipeline runs three automated `assert` test suites to guarantee production-grade integrity:

1. **Primary Key Uniqueness & Completeness:** Confirms zero null values and 100% unique primary keys (`booking_id`, `customer_id`, `payment_id`) across all cleaned datasets.
2. **Domain Boundaries & Standardization:** Verifies that all monetary fields are strictly positive and realistic (`0 < price < 1,000,000 PKR`), and confirms geographic standardization across exactly 12 Karachi neighborhoods.
3. **Referential & Chronological Integrity:** Validates that every payment links to a valid `booking_id`, no service is scheduled prior to its booking timestamp, and `is_flagged_fraud` contains strictly binary (`0`/`1`) values.

---

## Key Analytical Findings

### 1. Geographic Demand & Fulfillment
* **Top Demand Corridors:** **Korangi** leads Karachi in booking volume (**799 bookings**), followed closely by **Gulistan-e-Johar**, **FB Area**, and **DHA** (700+ bookings each). Together, these four zones account for over **36%** of total platform demand.
* **Uniform Fulfillment:** Service completion holds steady at **~50.6%** across both high-volume and mid-volume neighborhoods, indicating no regional operational bottlenecks.
* **Cancellation Leakage:** Roughly **24%** of bookings end in **Cancelled** or **No-Show** status.

### 2. Revenue & Payment Channel Mix
* **Diversified Revenue (~PKR 24.71M):** Collected revenue is evenly distributed across 6 payment rails, led by **EasyPaisa** (~PKR 4.39M) and **Card** (PKR 4.26M), followed by **Cash on Service** (PKR 4.06M), **JazzCash** (PKR 4.03M), **Raast** (PKR 4.03M), and **Sahulat Wallet** (PKR 3.94M).
* **Digital Dominance:** Cashless and mobile wallet transactions generate **~83.6% (PKR 20.65M+)** of total revenue.
* **Fraud Risk:** Overall flagged fraud is **1.16%** (59 of 5,088 transactions), with **Raast** (13 flags) and **Cash on Service** (11 flags) showing the highest anomaly counts.

### 3. Booking Channel Adoption & High-Ticket Orders
* **Channel Breakdown:** The **Mobile App** drives **49.7%** of bookings (median: **PKR 3,570**), while **Web** (**25.4%**, median: **PKR 3,670**) and the **AI Assistant** (**24.9%**, median: **PKR 3,400**) split the remaining volume nearly equally.
* **Premium Order Confidence:** High-ticket orders (**PKR 11,500 – PKR 24,940**) occur consistently across all channels—including the **AI Assistant**, demonstrating user trust in conversational booking for major home services.

---

## Strategic Recommendations

1. **Automated Multilingual Reminders:** Deploy automated WhatsApp/SMS reminders 24 hours prior to `scheduled_for` in the customer's `preferred_language` (**Urdu**, **English**, or **Roman Urdu**) to reduce the ~24% cancellation/no-show rate.
2. **Ingestion Guardrails & Fraud Controls:** Enforce strict schema validation on price and neighborhood fields at data ingestion, and introduce velocity rules plus OTP verification for high-value **Raast** and **Card** transactions.

---

## Tech Stack & Setup

* **Language:** Python 3
* **Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`
* **Environment:** Google Colab (`Sahulat_EDA_FemHack_2026.ipynb`)

### How to Run
1. Upload `bookings_messy.csv`, `customers_messy.csv`, and `payments_messy.csv` to `/content/` in your Colab runtime (or update the file paths accordingly).
2. Open `Sahulat_EDA_FemHack_2026.ipynb` in Google Colab and click **Runtime → Run all**.
3. Cleaned datasets (`bookings_cleaned.csv`, `customers_cleaned.csv`, `payments_cleaned.csv`) and analytical charts will be generated automatically.

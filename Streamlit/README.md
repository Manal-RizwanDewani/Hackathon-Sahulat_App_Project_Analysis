# Sahulat Insights — FemHack 2026

Interactive Streamlit dashboard for the cleaning and exploratory analysis in `Sahulat_EDA_FemHack_2026.ipynb`.

## Install and start

For a fresh setup with package-index access, open PowerShell in this folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

The workspace environment is already set up. Start it directly with:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Source files

The app automatically loads these files from the parent `Hackathon` folder, so users do not need to upload them:

- `bookings_messy.csv`
- `customers_messy.csv`
- `payments_messy.csv`

No upload is required; the dashboard reads these files automatically at startup.

## What is included

- Shared date, Karachi area, booking channel, and status filters.
- Overview of booking outcomes, monthly demand, area fulfillment, and linked payment activity.
- Booking channel, price distribution, and lead-time exploration.
- Service demand versus completion analysis.
- Customer profile, preferred-language, and neighborhood summaries. Customer names, email addresses, and phone numbers are not shown in charts or tables.
- Payment-method revenue and transaction flags, with a clear distinction between a review flag and confirmed fraud.
- Inspectable cleaning counts and rules based on the notebook pipelines.
- A booking outcome risk estimate based on smoothed historical completion, cancellation, and no-show rates.

Booking metrics count each cleaned booking once. Payment metrics count transactions, linked to bookings in the selected booking-date range. The dashboard intentionally does not copy the notebook's merged one-to-many payment join into booking counts.

## Notebook-specific cleaning notes

- Booking quote sentinels at or above PKR 1,000,000 are imputed by service median, matching the booking code.
- Payment amounts at or above PKR 100,000 are imputed from the matching booking quote, then the remaining payment median, matching the payment code.

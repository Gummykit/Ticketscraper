# Ticketscraper — Flight Price Alerts

Tracks flight prices for routes you care about and emails you when the price
drops to or below your target.

## How it works

- A small Flask web app lets you add/view/delete price alerts (origin,
  destination, dates, target price, email).
- Alerts are stored in a local SQLite database.
- A background scheduler (APScheduler) checks all active alerts against the
  [Travelpayouts Data API](https://travelpayouts.github.io/slate/#cheap-tickets)
  on a fixed interval (default every 6 hours).
- When the cheapest available offer is at or below your target price, you get
  an email via Gmail SMTP.

## Setup

1. Create a virtualenv and install dependencies:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your credentials:

   ```bash
   cp .env.example .env
   ```

   - **Travelpayouts**: sign up for free at
     https://www.travelpayouts.com/programs/100/tools/api and grab your API
     token to set `TRAVELPAYOUTS_TOKEN`. No paid plan needed — the Data API
     is free to use.
   - **Gmail**: generate a 16-character
     [App Password](https://myaccount.google.com/apppasswords) for the
     sending account and set `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD`.

3. Run the app:

   ```bash
   .venv/bin/python -m flask --app app.main run
   ```

   Visit http://127.0.0.1:5000 to add alerts. The scheduler starts
   automatically in the same process and checks prices every
   `CHECK_INTERVAL_HOURS` (default 6).

## Notes

- This runs the scheduler in-process with the Flask dev server, which is
  fine for personal use. For a production deployment, run it behind a real
  WSGI server (e.g. gunicorn with a single worker) so only one scheduler
  instance is active, or split the checker into a separate cron-triggered
  script.
- The Travelpayouts `/v1/prices/cheap` endpoint returns cached/aggregated
  "cheapest ticket found" data collected from real user searches (via
  Aviasales), not a live booking-grade quote — treat prices as a strong
  signal rather than an exact bookable fare, and always confirm on the
  airline/OTA site before purchasing.

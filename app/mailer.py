import smtplib
from email.mime.text import MIMEText

from app.config import config


def send_price_alert_email(to_email, alert, price, currency):
    subject = f"Price drop: {alert.origin} -> {alert.destination} now {currency} {price:.2f}"
    body = (
        f"Good news! A flight matching your alert is now available for {currency} {price:.2f},\n"
        f"at or below your target of {alert.currency} {alert.target_price:.2f}.\n\n"
        f"Route: {alert.route_label()}\n"
        f"Departure: {alert.departure_date}\n"
        f"Return: {alert.return_date or 'N/A'}\n\n"
        f"Prices change fast — book soon if you want to lock this in."
    )

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = config.GMAIL_ADDRESS
    msg["To"] = to_email

    if not config.GMAIL_ADDRESS or not config.GMAIL_APP_PASSWORD:
        raise RuntimeError(
            "Missing GMAIL_ADDRESS/GMAIL_APP_PASSWORD. Set them in your .env file."
        )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        server.sendmail(config.GMAIL_ADDRESS, [to_email], msg.as_string())

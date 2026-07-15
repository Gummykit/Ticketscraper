import logging
from datetime import datetime, date

from app.travelpayouts_client import travelpayouts_client, TravelpayoutsError
from app.mailer import send_price_alert_email
from app.models import SessionLocal, Alert

logger = logging.getLogger(__name__)


def check_all_alerts():
    session = SessionLocal()
    try:
        alerts = (
            session.query(Alert)
            .filter(Alert.active.is_(True))
            .filter(Alert.departure_date >= date.today())
            .all()
        )
        logger.info("Checking prices for %d active alert(s)", len(alerts))

        for alert in alerts:
            check_single_alert(session, alert)
    finally:
        session.close()


def check_single_alert(session, alert):
    try:
        price, currency = travelpayouts_client.cheapest_price(
            origin=alert.origin,
            destination=alert.destination,
            departure_date=alert.departure_date,
            return_date=alert.return_date,
            currency=alert.currency,
        )
    except TravelpayoutsError:
        logger.exception("Travelpayouts lookup failed for alert %s", alert.id)
        return

    alert.last_checked_at = datetime.utcnow()

    if price is None:
        session.commit()
        return

    if alert.lowest_price_seen is None or price < alert.lowest_price_seen:
        alert.lowest_price_seen = price

    if price <= alert.target_price:
        try:
            send_price_alert_email(alert.email, alert, price, currency)
            alert.last_notified_at = datetime.utcnow()
            logger.info(
                "Notified %s: %s -> %s at %s %.2f",
                alert.email, alert.origin, alert.destination, currency, price,
            )
        except Exception:
            logger.exception("Failed to send email for alert %s", alert.id)

    session.commit()

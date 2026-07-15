from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash

from app.models import SessionLocal, Alert
from app.price_checker import check_single_alert

bp = Blueprint("main", __name__)

AIRPORT_CODE_LEN = 3


@bp.route("/")
def index():
    session = SessionLocal()
    try:
        alerts = session.query(Alert).order_by(Alert.created_at.desc()).all()
        return render_template("index.html", alerts=alerts)
    finally:
        session.close()


@bp.route("/alerts", methods=["POST"])
def create_alert():
    form = request.form

    email = form.get("email", "").strip()
    origin = form.get("origin", "").strip().upper()
    destination = form.get("destination", "").strip().upper()
    departure_date = form.get("departure_date", "").strip()
    return_date = form.get("return_date", "").strip()
    target_price = form.get("target_price", "").strip()
    currency = form.get("currency", "USD").strip().upper() or "USD"

    errors = []
    if not email or "@" not in email:
        errors.append("A valid email is required.")
    if len(origin) != AIRPORT_CODE_LEN:
        errors.append("Origin must be a 3-letter airport code (e.g. JFK).")
    if len(destination) != AIRPORT_CODE_LEN:
        errors.append("Destination must be a 3-letter airport code (e.g. LAX).")

    parsed_departure = None
    parsed_return = None
    try:
        parsed_departure = datetime.strptime(departure_date, "%Y-%m-%d").date()
    except ValueError:
        errors.append("Departure date must be a valid date.")

    if return_date:
        try:
            parsed_return = datetime.strptime(return_date, "%Y-%m-%d").date()
        except ValueError:
            errors.append("Return date must be a valid date.")

    try:
        parsed_price = float(target_price)
        if parsed_price <= 0:
            errors.append("Target price must be greater than 0.")
    except ValueError:
        parsed_price = None
        errors.append("Target price must be a number.")

    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("main.index"))

    session = SessionLocal()
    try:
        alert = Alert(
            email=email,
            origin=origin,
            destination=destination,
            departure_date=parsed_departure,
            return_date=parsed_return,
            target_price=parsed_price,
            currency=currency,
        )
        session.add(alert)
        session.commit()
        flash("Alert created! We'll email you when prices drop.", "success")
    finally:
        session.close()

    return redirect(url_for("main.index"))


@bp.route("/alerts/<int:alert_id>/delete", methods=["POST"])
def delete_alert(alert_id):
    session = SessionLocal()
    try:
        alert = session.get(Alert, alert_id)
        if alert:
            session.delete(alert)
            session.commit()
            flash("Alert deleted.", "success")
    finally:
        session.close()
    return redirect(url_for("main.index"))


@bp.route("/alerts/<int:alert_id>/check-now", methods=["POST"])
def check_now(alert_id):
    session = SessionLocal()
    try:
        alert = session.get(Alert, alert_id)
        if alert:
            check_single_alert(session, alert)
            flash(f"Checked prices for {alert.route_label()}.", "success")
    finally:
        session.close()
    return redirect(url_for("main.index"))

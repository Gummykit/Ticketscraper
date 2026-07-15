import requests

from app.config import config

API_BASE_URL = "https://api.travelpayouts.com"


class TravelpayoutsError(Exception):
    pass


class TravelpayoutsClient:
    """Thin client for the Travelpayouts Data API (cheapest-ticket lookup)."""

    def cheapest_price(self, origin, destination, departure_date, return_date=None, currency="usd"):
        """Return (price, currency) for the cheapest known offer, or (None, None) if none found.

        Uses the /v1/prices/cheap endpoint, which returns cached/aggregated
        cheapest-ticket data (not a live booking-grade quote) grouped by
        number of stops.
        """
        if not config.TRAVELPAYOUTS_TOKEN:
            raise TravelpayoutsError(
                "Missing TRAVELPAYOUTS_TOKEN. Set it in your .env file."
            )

        params = {
            "origin": origin,
            "destination": destination,
            "depart_date": departure_date.isoformat(),
            "currency": currency.lower(),
        }
        if return_date:
            params["return_date"] = return_date.isoformat()

        resp = requests.get(
            f"{API_BASE_URL}/v1/prices/cheap",
            headers={"x-access-token": config.TRAVELPAYOUTS_TOKEN},
            params=params,
            timeout=20,
        )
        if resp.status_code != 200:
            raise TravelpayoutsError(
                f"Travelpayouts request failed: {resp.status_code} {resp.text}"
            )

        payload = resp.json()
        if not payload.get("success"):
            raise TravelpayoutsError(f"Travelpayouts error response: {payload}")

        destinations = payload.get("data") or {}
        offers = destinations.get(destination)
        if not offers:
            return None, None

        cheapest = min(offers.values(), key=lambda o: o["price"])
        return float(cheapest["price"]), currency.upper()


travelpayouts_client = TravelpayoutsClient()

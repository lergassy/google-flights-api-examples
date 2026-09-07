"""Who actually sells this flight, and for how much?

Google Flights lists several sellers per itinerary — the airline itself and the
agencies — often at different prices. This prints that table, with the local
currency each seller charges and a direct booking link.

    APIFY_TOKEN=... python who_sells_it.py DPS SIN 2026-11-10
"""

import os
import sys

from apify_client import ApifyClient

ACTOR = "lergassy/google-flights-scraper"


def flights_with_sellers(origin: str, destination: str, date: str) -> list[dict]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(
        run_input={
            "origin": origin,
            "destination": destination,
            "departureDate": date,
            "maxResults": 5,
            "resolveBookingOptions": True,
            "maxBookingResolutions": 3,
            "currency": "USD",
        }
    )
    rows = client.dataset(run.default_dataset_id).list_items().items
    return [r for r in rows if r.get("type") == "flight" and r.get("bookingOptions")]


if __name__ == "__main__":
    origin, destination, date = sys.argv[1], sys.argv[2], sys.argv[3]

    for flight in flights_with_sellers(origin, destination, date):
        print(f"\n{flight.get('airline')} — {flight['price']} {flight.get('currency')}")
        for option in flight["bookingOptions"]:
            local = ""
            if option.get("localPrice") and option.get("localCurrency") != flight.get("currency"):
                local = f"  ({option['localPrice']} {option['localCurrency']})"
            tag = "airline" if option.get("isAirline") else "agency"
            print(f"   {option['price']:>6} {flight.get('currency')}{local:<22} {option['seller']} [{tag}]")

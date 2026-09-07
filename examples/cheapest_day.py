"""Find the cheapest day to fly a route.

Google Flights shows a price calendar in its interface. This asks the same
question through the Apify Actor and prints the days sorted by price.

    pip install apify-client
    APIFY_TOKEN=... python cheapest_day.py DPS SIN 60
"""

import os
import sys

from apify_client import ApifyClient

ACTOR = "lergassy/google-flights-scraper"


def cheapest_days(origin: str, destination: str, days: int) -> list[dict]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(
        run_input={
            "origin": origin,
            "destination": destination,
            # Any future date anchors the calendar; the Actor walks `calendarDays` forward.
            "departureDate": "2026-11-10",
            "calendarDays": days,
            "calendarOnly": True,
            "currency": "USD",
        }
    )
    rows = client.dataset(run.default_dataset_id).list_items().items
    priced = [r for r in rows if r.get("type") == "calendar_day" and r.get("price")]
    return sorted(priced, key=lambda r: r["price"])


if __name__ == "__main__":
    origin, destination = sys.argv[1], sys.argv[2]
    days = int(sys.argv[3]) if len(sys.argv) > 3 else 60

    found = cheapest_days(origin, destination, days)
    if not found:
        raise SystemExit("No calendar prices came back for that route.")

    print(f"{origin} -> {destination}: {len(found)} priced days\n")
    for row in found[:10]:
        print(f"  {row['date']}  {row['price']:>6} {row.get('currency', '')}")

    best = found[0]
    print(f"\nCheapest: {best['date']} at {best['price']} {best.get('currency', '')}")

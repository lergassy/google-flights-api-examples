"""Where is it cheapest to fly from a given airport?

Answers the "anywhere" question Google Flights Explore answers, as rows you can
sort: destination city, country, price, airline, stops and duration.

    APIFY_TOKEN=... python explore_from.py DPS 15
"""

import os
import sys

from apify_client import ApifyClient

ACTOR = "lergassy/google-flights-scraper"


def explore(origin: str, limit: int) -> list[dict]:
    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor(ACTOR).call(
        run_input={
            "origin": origin,
            "exploreAnywhere": True,
            "departureDate": "2026-11-10",
            "maxDestinations": limit,
            "currency": "USD",
        }
    )
    rows = client.dataset(run.default_dataset_id).list_items().items
    found = [r for r in rows if r.get("type") == "destination" and r.get("price")]
    return sorted(found, key=lambda r: r["price"])


if __name__ == "__main__":
    origin = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 15

    print(f"Cheapest destinations from {origin}\n")
    for row in explore(origin, limit):
        stops = "nonstop" if not row.get("stops") else f"{row['stops']} stop(s)"
        hours = round((row.get("durationMinutes") or 0) / 60, 1)
        print(
            f"  {row['price']:>5} {row.get('currency', '')}  "
            f"{row.get('city', row['destination']):<22} {row.get('country', ''):<16} "
            f"{row.get('airline', ''):<20} {stops:<10} {hours}h"
        )

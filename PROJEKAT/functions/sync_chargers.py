import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import table
from functions.towns import town_from_address

OCM_URL = "https://api.openchargemap.io/v3/poi"


def fetch_chargers():
    """Downloads every charger in Serbia from Open Charge Map, as a list of dicts."""
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 5000,
        "compact": "true",
        "verbose": "false",
    }
    # OCM answers 403 to Python's default User-Agent.
    request = urllib.request.Request(
        f"{OCM_URL}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": "ev-chargers-matf/1.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def to_item(charger):
    """One OCM charger (see docs/ocm-primer.json) -> one item for our DynamoDB table."""
    address = charger["AddressInfo"]
    item = {
        "chargerId": str(charger["ID"]),
        "townRaw": address.get("Town"),
        "title": address.get("Title"),
        "addressLine1": address.get("AddressLine1"),
        "postcode": address.get("Postcode"),
        # boto3 refuses floats, DynamoDB numbers must be Decimal.
        "latitude": Decimal(str(address["Latitude"])),
        "longitude": Decimal(str(address["Longitude"])),
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified"),
    }
    # DynamoDB refuses an empty string as an index key, so a charger without a town has no "town" at all.
    town = town_from_address(address)
    if town:
        item["town"] = town
    return item


def handler(event, context):
    items = [to_item(charger) for charger in fetch_chargers()]
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
    print(f"Written {len(items)} chargers")
    return {"written": len(items)}


#posle ovoga run deploy i run invoke
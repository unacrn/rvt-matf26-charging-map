import json
import os
import urllib.parse
import urllib.request
from decimal import Decimal

from functions.db import scan_all, table
from functions.towns import town_from_address, town_name

OCM_URL = "https://api.openchargemap.io/v3/poi"


def fetch_chargers():
    params = {
        "key": os.environ["OCM_API_KEY"],
        "countrycode": "RS",
        "maxresults": 5000,
        "compact": "true",
        "verbose": "false",
    }
    request = urllib.request.Request(
        f"{OCM_URL}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": "ev-chargers-matf/1.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def to_item(charger):
    address = charger["AddressInfo"]
    item = {
        "chargerId": str(charger["ID"]),
        "townName": town_name(address),
        "title": address.get("Title"),
        "addressLine1": address.get("AddressLine1"),
        "postcode": address.get("Postcode"),
        "latitude": Decimal(str(address["Latitude"])),
        "longitude": Decimal(str(address["Longitude"])),
        "numberOfPoints": charger.get("NumberOfPoints"),
        "isRecentlyVerified": charger.get("IsRecentlyVerified"),
    }
    town = town_from_address(address)
    if town:
        item["town"] = town
    return item


def handler(event, context):
    items = [to_item(charger) for charger in fetch_chargers()]
    if not items:
        print("OCM returned no chargers, the table is unchanged")
        return {"written": 0, "deleted": 0}

    stored_ids = {item["chargerId"] for item in scan_all(ProjectionExpression="chargerId")}
    removed = stored_ids - {item["chargerId"] for item in items}
    with table.batch_writer() as batch:
        for item in items:
            batch.put_item(Item=item)
        for charger_id in removed:
            batch.delete_item(Key={"chargerId": charger_id})
    print(f"Written {len(items)} chargers, deleted {len(removed)}")
    return {"written": len(items), "deleted": len(removed)}

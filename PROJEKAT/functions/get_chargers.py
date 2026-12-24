from boto3.dynamodb.conditions import Key

from functions.db import table
from functions.responses import json_response
from functions.towns import normalize_town


def handler(event, context):
    # queryStringParameters is None when there are no parameters.
    params = event.get("queryStringParameters") or {}
    town = normalize_town(params.get("town"))
    if not town:
        return json_response(400, {"error": "Upiši naziv grada, npr. Beograd"})

    result = table.query(IndexName="town-index", KeyConditionExpression=Key("town").eq(town))
    print(f"Town {town} has {result['Count']} chargers. Scanned {result['ScannedCount']} items")
    chargers = result["Items"]
    return json_response(200, {"town": town, "count": len(chargers), "chargers": chargers})

from functions.db import scan_all
from functions.responses import json_response


def handler(event, context):
    chargers = scan_all()
    print(f"All of Serbia: {len(chargers)} chargers")
    return json_response(200, {"count": len(chargers), "chargers": chargers})

import os

import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def scan_all(**options):
    items = []
    while True:
        page = table.scan(**options)
        items.extend(page["Items"])
        if "LastEvaluatedKey" not in page:
            return items
        options["ExclusiveStartKey"] = page["LastEvaluatedKey"]

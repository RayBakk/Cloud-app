import hmac
import json
import os
import uuid
from datetime import datetime, timezone

import boto3

from validation import ValidationError, parse_upload

BUCKET = os.environ["FILES_BUCKET"]
TABLE = os.environ["TABLE_NAME"]
KEY_PARAM = os.environ["API_KEY_PARAM"]

s3 = boto3.client("s3")
table = boto3.resource("dynamodb").Table(TABLE)
ssm = boto3.client("ssm")
_api_key = None


def get_api_key():
    global _api_key
    if _api_key is None:
        result = ssm.get_parameter(Name=KEY_PARAM, WithDecryption=True)
        _api_key = result["Parameter"]["Value"]
    return _api_key


def respond(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    supplied = headers.get("x-api-key", "").encode()
    if not hmac.compare_digest(supplied, get_api_key().encode()):
        return respond(401, {"error": "unauthorized"})

    try:
        body = json.loads(event.get("body") or "{}")
        filename, description, data = parse_upload(body)
    except (json.JSONDecodeError, ValidationError) as error:
        return respond(400, {"error": str(error)})

    file_id = uuid.uuid4().hex
    s3_key = f"{file_id}/{filename}"
    s3.put_object(Bucket=BUCKET, Key=s3_key, Body=data)
    table.put_item(
        Item={
            "id": file_id,
            "filename": filename,
            "description": description,
            "s3_key": s3_key,
            "size": len(data),
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    return respond(201, {"id": file_id, "filename": filename})
